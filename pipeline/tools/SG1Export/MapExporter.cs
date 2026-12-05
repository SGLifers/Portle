using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Assets.Exports;
using CUE4Parse.UE4.Assets.Exports.Component;
using CUE4Parse.UE4.Assets.Exports.Component.StaticMesh;
using CUE4Parse.UE4.Objects.UObject;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;
using System.Security.Cryptography;
using System.Text;

public static class MapExporter {
 public static void Run(DefaultFileProvider provider,string output,string executableSha256){
  PropertyUtil.SearchPropertyInTemplate=true;
  Directory.CreateDirectory(Path.Combine(output,"meshes"));
  var table=provider.LoadPackage("PortalWars/Content/Globals/Maps.uasset").GetExports().Single(o=>o.ExportType=="DataTable");
  var rows=JObject.FromObject(table)["Rows"]!.Children<JProperty>().Select(p=>p.Value).Where(r=>r["Selectability"]!.Values<string>().Contains("EMapSelectability::Default")).ToArray();
  var roster=rows.Select(r=>new {id="MAP_SG1_"+r["MapName"]!.Value<string>(),name=r["DisplayName"]!["SourceString"]!.Value<string>(),root="/Game/Maps/"+r["MapName"]!.Value<string>()}).ToArray();
  var meshes=new Dictionary<string,object>();var packages=new Dictionary<string,object>(StringComparer.OrdinalIgnoreCase);
  var todo=new Queue<string>(roster.Select(r=>r.root));
  while(todo.TryDequeue(out var world)){
   if(packages.ContainsKey(world))continue;
   var path="PortalWars/Content/"+world[6..]+".umap";
   var exports=provider.LoadPackage(path).GetExports().ToArray();
   var streaming=new List<object>();
   foreach(var obj in exports.Where(o=>o.ExportType=="LevelStreamingAlwaysLoaded")){
    var properties=JObject.FromObject(obj)["Properties"]!;
    var dest=properties["WorldAsset"]?["AssetPathName"]?.Value<string>()?.Split('.')[0]??throw new InvalidDataException("Unresolved SG1 streamed world");
    streaming.Add(new {world=dest,transform=properties["LevelTransform"]});todo.Enqueue(dest);
   }
   var walls=new List<object>();
   foreach(var actor in exports.Where(o=>o.ExportType.Contains("PortalWall")&&!o.ExportType.Contains("Component"))){
    var ancestry=new List<string>();var cls=actor.Class?.Load<UClass>();
    while(cls is not null){ancestry.Add(cls.Name);cls=cls.SuperStruct?.Load<UClass>();}
    var kind=ancestry.Contains("PortalWall_Cube")?"cube":ancestry.Contains("PortalWall_Circular")?"circle":ancestry.Contains("PortalWall")?"rectangle":null;
    if(kind is null)throw new InvalidDataException("Unsupported SG1 portal actor: "+actor.ExportType);
    if(!actor.GetOrDefault("bValidForPlayer",true))continue;
    var root=actor.GetOrDefault<FPackageIndex>("Mesh")?.Load<USceneComponent>()??actor.GetOrDefault<FPackageIndex>("RootComponent")?.Load<USceneComponent>()??throw new InvalidDataException("Unresolved SG1 portal root");
    var mesh=(root as UStaticMeshComponent)?.GetLoadedStaticMesh()??throw new InvalidDataException("Unresolved SG1 portal mesh");
    var meshPath=mesh.GetPathName();var mid=Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(meshPath))).ToLowerInvariant()[..20];
    if(!meshes.ContainsKey(mid)){
     var lod=mesh.RenderData?.LODs?.FirstOrDefault(l=>l.PositionVertexBuffer?.Verts.Length>0&&l.IndexBuffer?.Buffer?.Length>0)??throw new InvalidDataException("Unreadable SG1 portal geometry: "+meshPath);
     var vertices=lod.PositionVertexBuffer!.Verts;var indices=lod.IndexBuffer!.Buffer!;
     using(var writer=new BinaryWriter(File.Create(Path.Combine(output,"meshes",mid+".bin")))){
      writer.Write(vertices.Length);writer.Write(indices.Length);foreach(var v in vertices){writer.Write(v.X);writer.Write(v.Y);writer.Write(v.Z);}foreach(var i in indices)writer.Write(i);
     }
     var normals=lod.VertexBuffer?.UV??throw new InvalidDataException("Missing SG1 mesh normals");
     if(normals.Length!=vertices.Length)throw new InvalidDataException("Mismatched SG1 mesh normals");
     using(var writer=new BinaryWriter(File.Create(Path.Combine(output,"meshes",mid+".normals.bin"))))foreach(var vertex in normals){var n=vertex.Normal[2];writer.Write(n.X);writer.Write(n.Y);writer.Write(n.Z);}
     meshes[mid]=new {id=mid,path=meshPath};
    }
    walls.Add(new {name=actor.GetPathName(),kind,ancestry,mesh=mid,transform=root.GetAbsoluteTransform()});
   }
   packages[world]=new {world,streaming,walls};Console.WriteLine($"SG1 package {packages.Count}: {walls.Count} portal actors");
  }
  File.WriteAllText(Path.Combine(output,"maps.json"),JsonConvert.SerializeObject(new {version=1,engine="GAME_UE4_27",executableSha256,roster,packages=packages.Values,meshes=meshes.Values},Formatting.Indented));
  Console.WriteLine($"Exported {roster.Length} playable SG1 maps across {packages.Count} active packages");
 }
}
