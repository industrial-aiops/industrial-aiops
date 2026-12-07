// Copyright (c) 2026 wei <zhouwei008@gmail.com>
// SPDX-License-Identifier: MIT
// Lab-only capture plugin. Build/load/ABI acceptance is deferred to the weekend.
#include <plugin_api.h>
#include <config_category.h>
#include <cerrno>
#include <chrono>
#include <fcntl.h>
#include <mutex>
#include <string>
#include <sys/stat.h>
#include <unistd.h>

namespace {
const char *configuration = R"json({
 "plugin":{"description":"Lab notification capture only","type":"string","default":"iaiops_capture","readonly":"true"},
 "enable":{"description":"Enable on disposable lab only","type":"boolean","default":"false"},
 "path":{"description":"New absolute output file in a private existing directory","type":"string","default":"/var/tmp/iaiops-fledge-capture/events.jsonl"},
 "notification":{"description":"Only capture this synthetic notification name","type":"string","default":"iaiops-lab"}
})json";
PLUGIN_INFORMATION information = {"iaiops_capture", "0.1.0", 0,
    PLUGIN_TYPE_NOTIFICATION_DELIVERY, "1.0.0", configuration};
struct Capture {
    int fd;
    std::string notification;
    std::mutex lock;
    unsigned count = 0;
    bool failed = false;
    Capture(int file, const std::string &name) : fd(file), notification(name) {}
    ~Capture() { close(fd); }
};
std::string quote(const std::string &value) {
    static const char hex[] = "0123456789abcdef";
    std::string result = "\"";
    for (unsigned char c : value) {
        if (c == '"' || c == '\\') { result += '\\'; result += c; }
        else if (c < 0x20 || c >= 0x7f) {
            // Escape non-ASCII bytes too: payload bytes remain recoverable even
            // if an upstream plugin supplied text that is not valid UTF-8.
            result += "\\u00"; result += hex[c >> 4]; result += hex[c & 15];
        } else result += c;
    }
    return result + "\"";
}
}

extern "C" {
PLUGIN_INFORMATION *plugin_info() { return &information; }

PLUGIN_HANDLE plugin_init(ConfigCategory *config) {
    try {
        if (!config) return nullptr;
        const std::string path = config->getValue("path");
        const std::string name = config->getValue("notification");
        if (path.empty() || path[0] != '/' || name.empty()) return nullptr;
        // Never append a previous run or follow a final-component symlink.
        int fd = open(path.c_str(), O_CREAT | O_EXCL | O_WRONLY | O_CLOEXEC | O_NOFOLLOW, 0600);
        if (fd < 0) return nullptr;
        try { return new Capture(fd, name); }
        catch (...) { close(fd); return nullptr; }
    } catch (...) { return nullptr; }
}

bool plugin_deliver(PLUGIN_HANDLE handle, const std::string &delivery,
                    const std::string &notification, const std::string &reason,
                    const std::string &message) {
    (void)message; // Custom text can contain secrets; it is deliberately not captured.
    try {
        auto *capture = static_cast<Capture *>(handle);
        if (!capture || notification != capture->notification || reason.size() > 262144)
            return false;
        std::lock_guard<std::mutex> guard(capture->lock);
        if (capture->failed || capture->count >= 64) return false;
        auto millis = std::chrono::duration_cast<std::chrono::milliseconds>(
            std::chrono::system_clock::now().time_since_epoch()).count();
        const std::string line = "{\"kind\":\"actual_plugin_callback\",\"encoding\":\"latin1-bytes\","
            "\"received_unix_ms\":" + std::to_string(millis) +
            ",\"delivery\":" + quote(delivery) + ",\"notification\":" + quote(notification) +
            ",\"reason_raw\":" + quote(reason) + "}\n";
        size_t written = 0;
        while (written < line.size()) {
            ssize_t n = write(capture->fd, line.data() + written, line.size() - written);
            if (n < 0 && errno == EINTR) continue;
            if (n <= 0) { capture->failed = true; return false; }
            written += static_cast<size_t>(n);
        }
        if (fsync(capture->fd)) { capture->failed = true; return false; }
        ++capture->count;
        return true;
    } catch (...) { return false; }
}

void plugin_shutdown(PLUGIN_HANDLE handle) { delete static_cast<Capture *>(handle); }
}
