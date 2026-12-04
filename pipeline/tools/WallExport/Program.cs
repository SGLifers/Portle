using CUE4Parse.Compression;
using CUE4Parse.Encryption.Aes;
using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Objects.Core.Misc;
using CUE4Parse.UE4.Objects.UObject;
using CUE4Parse.UE4.Assets.Exports.Component;
using CUE4Parse.UE4.Assets.Exports;
using CUE4Parse.UE4.Versions;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;
using Serilog;

Log.Logger = new LoggerConfiguration().WriteTo.Console(standardErrorFromLevel:Serilog.Events.LogEventLevel.Verbose).CreateLogger();
using var provider = new DefaultFileProvider(args[0],SearchOption.TopDirectoryOnly,new VersionContainer(EGame.GAME_Splitgate2),StringComparer.OrdinalIgnoreCase);
provider.Initialize();
provider.MappingsContainer=new LocalMappings("data/mappings.json");
provider.SubmitKey(new FGuid(),new FAesKey(File.ReadAllText("data/key.txt").Trim()));
provider.Mount();provider.PostMount();
OodleHelper.Initialize(Path.GetFullPath(".tools/oodle-data-shared.dll"));
PropertyUtil.SearchPropertyInTemplate=true;
string Virtual(string name) {
 var m=System.Text.RegularExpressions.Regex.Match(name,@"/Maps/(MAP_[^/]+)/Content/(.+)\.umap$");
 return m.Success ? "/"+m.Groups[1].Value+"/"+m.Groups[2].Value : name[..^5];
}
var maps=provider.Files.Keys.Where(k=>k.EndsWith(".umap",StringComparison.OrdinalIgnoreCase)).ToArray();
var lookup=maps.GroupBy(Virtual,StringComparer.OrdinalIgnoreCase).ToDictionary(g=>g.Key,g=>g.First(),StringComparer.OrdinalIgnoreCase);
var paths=maps.Where(k=>k.Contains("/"+args[1]+"/",StringComparison.OrdinalIgnoreCase)).Order().ToList();
var queued=new HashSet<string>(paths.Select(Virtual),StringComparer.OrdinalIgnoreCase);
var packages=new List<object>();var errors=new List<object>();
for(int i=0;i<paths.Count;i++) {
 var path=paths[i];
 try {
  var exports=provider.LoadPackage(path).GetExports().ToArray();
  var json=JArray.Parse(JsonConvert.SerializeObject(exports));
  var streaming=new List<string>();var levelTransforms=new Dictionary<string,JToken?>();
  foreach(var obj in json.OfType<JObject>().Where(o=>o["Type"]?.Value<string>()=="LevelStreamingAlwaysLoaded")) {
   var prop=obj["Properties"] as JObject;
   var dest=prop?.Properties().FirstOrDefault(p=>p.Name.StartsWith("WorldAsset"))?.Value["AssetPathName"]?.Value<string>()?.Split('.')[0];
   if(dest is null)continue;
   streaming.Add(dest);levelTransforms[dest]=prop?.Properties().FirstOrDefault(p=>p.Name.StartsWith("LevelTransform"))?.Value;
   if(queued.Add(dest))paths.Add(lookup.TryGetValue(dest,out var actual)?actual:dest);
  }
  var walls=new List<object>();
  foreach(var actor in exports.Where(o=>o.ExportType.Contains("PortalWall")&&!o.ExportType.Contains("Component")&&!o.ExportType.Contains("Visuals"))) {
   var root=actor.GetOrDefault<FPackageIndex>("Mesh")?.Load<USceneComponent>()??actor.GetOrDefault<FPackageIndex>("RootComponent")?.Load<USceneComponent>();
   var props=new Dictionary<string,object?>();
   foreach(var key in new[]{"bValidForPlayer","bIsDoubleSided","bLaunchPortalWall","WallOrigin","WallScale"})if(actor.TryGetValue<object>(out var v,key))props[key]=v;
   walls.Add(new {name=actor.GetPathName(),type=actor.ExportType,component=root?.GetPathName(),transform=root?.GetAbsoluteTransform(),properties=props});
  }
  packages.Add(new {path,world=Virtual(path),streaming,levelTransforms,walls,exports=exports.Length});
 }catch(Exception e){errors.Add(new {path,error=e.ToString()});}
 if(i%25==0)Console.Error.WriteLine($"COUNT {i+1}/{paths.Count}");
}
File.WriteAllText(args[2],JsonConvert.SerializeObject(new {feature=args[1],packages,errors},Formatting.Indented));
Console.WriteLine($"Finished {args[1]}: {packages.Count} packages, {errors.Count} package errors");
