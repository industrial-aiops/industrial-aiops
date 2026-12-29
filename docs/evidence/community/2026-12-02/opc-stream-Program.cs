using System.Text;
using System.Text.Json;
using System.Xml;
var rows = new List<object>();
foreach (var input in new[]{"<root><value>1</value></root>", "{\"value\":1}"}) {
    using var source = new MemoryStream(Encoding.UTF8.GetBytes(input));
    using var stream = new MemoryStream();
    await source.CopyToAsync(stream);
    var observed = Encoding.UTF8.GetString(stream.GetBuffer());
    var corrected = Encoding.UTF8.GetString(stream.ToArray());
    bool parsed = true; string error = "";
    try { if (input[0]=='<') { new XmlDocument().LoadXml(observed); } else { using var doc = JsonDocument.Parse(observed); } }
    catch (Exception ex) { parsed = false; error = ex.GetType().Name; }
    if (observed == input || corrected != input) throw new Exception("Unexpected probe result");
    rows.Add(new {input_length=input.Length, stream_length=stream.Length, capacity=stream.Capacity, observed_length=observed.Length, null_padding=observed.Count(c=>c=='\0'), parsed, error, corrected_roundtrip=corrected==input});
}
Console.WriteLine(JsonSerializer.Serialize(new {scope="Exact stream conversion expression; not a live Cloud Library request", cases=rows}));
