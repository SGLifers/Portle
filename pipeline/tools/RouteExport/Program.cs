using CUE4Parse.Compression;
using CUE4Parse.Encryption.Aes;
using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Objects.Core.Misc;
using CUE4Parse.UE4.Versions;
using Serilog;

if (args.Length != 4) throw new ArgumentException("RouteExport <paks> <feature> <output> <atlas-root>");
var atlas = Path.GetFullPath(args[3]);
var mappings = Path.Combine(atlas,"data/mappings.json");
Environment.SetEnvironmentVariable("ATLAS_MAPPING_FILE",mappings);
Log.Logger = new LoggerConfiguration().WriteTo.Console(standardErrorFromLevel:Serilog.Events.LogEventLevel.Verbose).WriteTo.Sink(new DiagnosticSink()).CreateLogger();
using var provider = new DefaultFileProvider(args[0],SearchOption.TopDirectoryOnly,new VersionContainer(EGame.GAME_Splitgate2),StringComparer.OrdinalIgnoreCase);
provider.Initialize();provider.MappingsContainer = new LocalMappings(mappings);
provider.SubmitKey(new FGuid(),new FAesKey(File.ReadAllText(Path.Combine(atlas,"data/key.txt")).Trim()));
provider.Mount();provider.PostMount();
OodleHelper.Initialize(Path.Combine(atlas,".tools",OperatingSystem.IsWindows()?"oodle-data-shared.dll":"liboodle-data-shared.so"));
string Resolve(string path) {
    if (!path.StartsWith('/')) return path;
    var parts=path.TrimStart('/').Split('/',2);
    if(parts[0]=="Game") return "PortalWars2/Content/"+parts[1]+".uasset";
    if(parts[0]=="Engine") return "Engine/Content/"+parts[1]+".uasset";
    return provider.Files.Keys.Single(k=>k.Contains("/"+parts[0]+"/",StringComparison.OrdinalIgnoreCase)&&k.EndsWith("/Content/"+parts[1]+".uasset",StringComparison.OrdinalIgnoreCase));
}
if (args[1] == "--descriptors") {
    var paths = provider.Files.Keys.Where(k => k.Contains("/AD_",StringComparison.OrdinalIgnoreCase) && k.EndsWith(".uasset",StringComparison.OrdinalIgnoreCase)).Order().ToArray();
    Directory.CreateDirectory(args[2]);
    File.WriteAllText(Path.Combine(args[2],"descriptors.json"),Newtonsoft.Json.JsonConvert.SerializeObject(paths));
    return;
}
// Read-only diagnostics for collision/default inheritance. Private output only;
// never interpret an absent serialized property as a proven engine default.
if (args[1].StartsWith("--inspect-packages=")) {
    var paths=Newtonsoft.Json.JsonConvert.DeserializeObject<string[]>(File.ReadAllText(args[1][19..]))!;
    Directory.CreateDirectory(args[2]);
    foreach (var path in paths) {
        var exports=provider.LoadPackage(Resolve(path)).GetExports().ToArray();
        File.WriteAllText(Path.Combine(args[2],FeatureExporter.Id(path)+".json"),Newtonsoft.Json.JsonConvert.SerializeObject(new {path,exports},Newtonsoft.Json.Formatting.Indented));
    }
    return;
}
if (args[1].StartsWith("--community-prototypes=")) {
    var paths=Newtonsoft.Json.JsonConvert.DeserializeObject<string[]>(File.ReadAllText(args[1][23..]))!;
    CommunityExporter.Run(provider,paths,args[2],Resolve);return;
}
FeatureExporter.Run(provider,args[1],args[2]);
