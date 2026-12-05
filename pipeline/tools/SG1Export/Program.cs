using CUE4Parse.Compression;
using CUE4Parse.Encryption.Aes;
using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Objects.Core.Misc;
using CUE4Parse.UE4.Versions;
using Newtonsoft.Json;
using System.Security.Cryptography;
using Serilog;

if(args.Length<4)throw new ArgumentException("SG1Export <paks> <atlas-root> <private-output> <list|export|collision|collision-config> [filter]");
var output=Path.GetFullPath(args[2]);Directory.CreateDirectory(output);
Log.Logger=new LoggerConfiguration().MinimumLevel.Warning().WriteTo.Console(standardErrorFromLevel:Serilog.Events.LogEventLevel.Warning).WriteTo.Sink(new DiagnosticSink()).CreateLogger();
using var provider=new DefaultFileProvider(args[0],SearchOption.TopDirectoryOnly,new VersionContainer(EGame.GAME_UE4_27),StringComparer.OrdinalIgnoreCase);
provider.Initialize();
var keyFile=Path.Combine(output,"key.txt");
if(!File.Exists(keyFile))throw new FileNotFoundException("Configure the SG1 archive key in the private output directory");
provider.SubmitKey(new FGuid(),new FAesKey(File.ReadAllText(keyFile).Trim()));
provider.Mount();provider.PostMount();
if(args[3]=="list"){
    var filter=args.ElementAtOrDefault(4)??".umap";
    var files=provider.Files.Keys.Where(k=>k.Contains(filter,StringComparison.OrdinalIgnoreCase)).Order().ToArray();
    File.WriteAllText(Path.Combine(output,"index.json"),JsonConvert.SerializeObject(new{files},Formatting.Indented));
    Console.WriteLine($"Indexed {files.Length} matching SG1 assets");return;
}
OodleHelper.Initialize(Path.Combine(Path.GetFullPath(args[1]),".tools/oodle-data-shared.dll"));
if(args[3]=="collision-config"){
    var sections=new List<object>();
    foreach(var path in provider.Files.Keys.Where(p=>p.EndsWith(".ini",StringComparison.OrdinalIgnoreCase))){
        var bytes=provider.SaveAsset(path);var text=System.Text.Encoding.UTF8.GetString(bytes);var active=false;var lines=new List<string>();
        foreach(var raw in text.Split('\n')){var line=raw.Trim();if(line.StartsWith('['))active=line.Equals("[/Script/Engine.CollisionProfile]",StringComparison.OrdinalIgnoreCase);else if(active&&line.Length>0&&!line.StartsWith(';'))lines.Add(line);}
        if(lines.Count>0)sections.Add(new {path,sha256=Convert.ToHexString(SHA256.HashData(bytes)).ToLowerInvariant(),lines});
    }
    Directory.CreateDirectory(Path.Combine(output,"collision"));
    File.WriteAllText(Path.Combine(output,"collision/config.json"),JsonConvert.SerializeObject(sections,Formatting.Indented));
    Console.WriteLine($"Read collision settings from {sections.Count} installed config files");return;
}
if(args[3] is "export" or "collision"){
    var executable=Path.Combine(Directory.GetParent(Path.GetFullPath(args[0]))!.Parent!.FullName,"Binaries/Win64/PortalWars-Win64-Shipping.exe");
    using var stream=File.OpenRead(executable);var hash=Convert.ToHexString(SHA256.HashData(stream)).ToLowerInvariant();
    if(hash!="2f41c2a30ba4dec8b287949852782dfb1595fb72c0a7b165162d6ff18b03cd60")throw new InvalidDataException("SG1 build does not match the pinned reader");
    if(args[3]=="export")MapExporter.Run(provider,output,hash);
    else CollisionExporter.Run(provider,output,hash,args.ElementAtOrDefault(4));
    return;
}
throw new ArgumentException("Unsupported command");
