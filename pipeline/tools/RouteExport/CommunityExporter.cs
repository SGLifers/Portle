using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Assets.Exports;
using CUE4Parse.UE4.Assets.Exports.Component;
using CUE4Parse.UE4.Assets.Exports.Component.StaticMesh;
using CUE4Parse.UE4.Assets.Exports.StaticMesh;
using CUE4Parse.UE4.Objects.UObject;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;

public static class CommunityExporter {
 public static void Run(DefaultFileProvider provider,string[] paths,string output,Func<string,string> resolve){
  Directory.CreateDirectory(output);Directory.CreateDirectory(Path.Combine(output,"meshes"));
  PropertyUtil.SearchPropertyInTemplate=true;
  var rows=new List<object>();var meshes=new Dictionary<string,object>();
  foreach(var path in paths){
   try {
    var descriptor=provider.LoadPackage(resolve(path)).GetExports().First(o=>o.ExportType=="CC1047ActorDescriptor");
    var props=JObject.FromObject(descriptor)["Properties"]!;
    var uri=props.Children<JProperty>().First(p=>p.Name.Split('[')[0]=="ActorClass").Value["AssetPathName"]!.Value<string>()!;
    if(uri.StartsWith("/Script/")){rows.Add(new {id=descriptor.Name,actorClass=uri,native=true});continue;}
    var exports=provider.LoadPackage(resolve(uri.Split('.')[0])).GetExports().ToArray();
    var cls=exports.OfType<UClass>().First();var cdo=cls.ClassDefaultObject.Load()!;
    var ancestry=new List<string>();UClass? ancestor=cls;
    while(ancestor is not null){ancestry.Add(ancestor.Name);ancestor=ancestor.SuperStruct?.Load<UClass>();}
    var component=cdo.GetOrDefault<FPackageIndex>("Mesh")?.Load<USceneComponent>()??cdo.GetOrDefault<FPackageIndex>("StaticMeshComponent")?.Load<USceneComponent>()??cdo.GetOrDefault<FPackageIndex>("RootComponent")?.Load<USceneComponent>();
    var mesh=(component as UStaticMeshComponent)?.GetLoadedStaticMesh();
    string? mid=null;
    if(mesh is not null){
     var meshPath=mesh.GetPathName().Split('.')[0];mid=FeatureExporter.Id(meshPath);
     if(!meshes.ContainsKey(mid)){
      var lod=mesh.RenderData?.LODs?.FirstOrDefault(l=>l.PositionVertexBuffer?.Verts.Length>0&&l.IndexBuffer?.Buffer?.Length>0)??throw new InvalidDataException("No readable mesh geometry");
      var verts=lod.PositionVertexBuffer!.Verts;var indices=lod.IndexBuffer!.Buffer!;
      using(var writer=new BinaryWriter(File.Create(Path.Combine(output,"meshes",mid+".bin")))){
       writer.Write(verts.Length);writer.Write(indices.Length);foreach(var v in verts){writer.Write(v.X);writer.Write(v.Y);writer.Write(v.Z);}foreach(var i in indices)writer.Write(i);
      }
      var body=mesh.BodySetup.Load();meshes[mid]=new {id=mid,path=meshPath,body=body is null?null:JToken.FromObject(body)};
     }
    }
    var inherited=new Dictionary<string,object?>();
    foreach(var key in new[]{"bValidForPlayer","bIsDoubleSided","bLaunchPortalWall","AddFrame","WallOrigin","WallScale","FrameMesh"})if(cdo.TryGetValue<object>(out var value,key))inherited[key]=value;
    rows.Add(new {id=descriptor.Name,actorClass=uri,ancestry,mesh=mid,rootType=component?.ExportType,transform=component?.GetAbsoluteTransform(),collision=component?.GetOrDefault<object>("BodyInstance"),properties=inherited});
   }catch(Exception e){rows.Add(new {id=Path.GetFileNameWithoutExtension(path),error=e.Message});}
  }
  File.WriteAllText(Path.Combine(output,"prototypes.json"),JsonConvert.SerializeObject(new {rows,meshes=meshes.Values},Formatting.Indented));
 }
}
