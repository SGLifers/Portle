using CUE4Parse.FileProvider;
using CUE4Parse.UE4.Assets.Exports;
using CUE4Parse.UE4.Assets.Exports.Component;
using CUE4Parse.UE4.Assets.Exports.Component.StaticMesh;
using CUE4Parse.UE4.Assets.Exports.StaticMesh;
using CUE4Parse.UE4.Assets.Exports.Component.SkeletalMesh;
using CUE4Parse.UE4.Assets.Exports.Component.SplineMesh;
using CUE4Parse.UE4.Assets.Exports.SkeletalMesh;
using CUE4Parse.UE4.Objects.Core.Math;
using CUE4Parse.UE4.Objects.PhysicsEngine;
using CUE4Parse.UE4.Objects.Engine;
using CUE4Parse.UE4.Objects.UObject;
using Newtonsoft.Json;
using Newtonsoft.Json.Linq;

public static class CollisionExporter {
 static List<string> Ancestry(UObject obj){var result=new List<string>();var cls=obj.Class?.Load<UClass>();while(cls is not null){result.Add(cls.Name);cls=cls.SuperStruct?.Load<UClass>();}return result;}
 static object? Skeletal(UPrimitiveComponent component){
  if(component is not USkeletalMeshComponent sk)return null;
  var mesh=sk.GetSkeletalMesh().Load<USkeletalMesh>();if(mesh is null)return new{assigned=false};
  var physics=(sk.GetOrDefault<FPackageIndex>("PhysicsAssetOverride")??mesh.PhysicsAsset)?.Load<UPhysicsAsset>();
  return new{assigned=true,path=mesh.GetPathName(),perPoly=mesh.bEnablePerPolyCollision||sk.GetOrDefault("bEnablePerPolyCollision",false),
   bones=mesh.ReferenceSkeleton.FinalRefBoneInfo.Select((b,i)=>new{name=b.Name.Text,parent=b.ParentIndex,transform=mesh.ReferenceSkeleton.FinalRefBonePose[i]}).ToArray(),
   bodies=physics?.SkeletalBodySetups.Select(p=>p.Load<USkeletalBodySetup>()??throw new InvalidDataException("Missing skeletal physics body")).Select(b=>new{bone=b.BoneName.Text,body=JToken.FromObject(b)}).ToArray()};
 }
 static object? Spline(UStaticMeshComponent component,UStaticMesh mesh){
  if(component is not USplineMeshComponent spline)return null;
  var body=mesh.BodySetup.Load<UBodySetup>()??throw new InvalidDataException("Missing spline collision source");
  if(body.AggGeom is null)throw new InvalidDataException("Missing spline aggregate geometry");
  var json=JObject.FromObject(body);var props=(JObject)json["Properties"]!;
  // The engine deforms native convex vertices before cooking each spline's
  // convex hulls. Preserve those points; Python builds conservative bounds.
  var convexes=new List<object>();
  foreach(var convex in body.AggGeom.ConvexElems??[]){
   var verts=convex.VertexData.Select(v=>{
    var p=convex.Transform.TransformPosition(v);var slice=spline.CalcSliceTransform(USplineMeshComponent.GetAxisValueRef(p,spline.ForwardAxis));
    if(spline.ForwardAxis==ESplineMeshAxis.X)p.X=0;else if(spline.ForwardAxis==ESplineMeshAxis.Y)p.Y=0;else p.Z=0;
    return slice.TransformPosition(p);
   }).ToArray();
   convexes.Add(new{VertexData=verts,IndexData=Array.Empty<int>(),Transform=FTransform.Identity});
  }
  foreach(var entry in ((JObject)props["AggGeom"]!).Properties())if(entry.Name!="ConvexElems"&&entry.Value is JArray list&&list.Count>0)throw new InvalidDataException("Unsupported non-convex spline primitive");
  props["AggGeom"]=JObject.FromObject(new{ConvexElems=convexes});
  return new{body=json,source="native spline-deformed convex vertices; conservative bounds"};
 }
 public static void Run(DefaultFileProvider provider,string output,string executableSha256,string? filter){
  PropertyUtil.SearchPropertyInTemplate=true;
  var report=JObject.Parse(File.ReadAllText(Path.Combine(output,"maps.json")));
  if(report["executableSha256"]!.Value<string>()!=executableSha256)throw new InvalidDataException("Portal export build mismatch");
  var directory=Path.Combine(output,"collision");Directory.CreateDirectory(directory);Directory.CreateDirectory(Path.Combine(directory,"meshes"));
  var packages=report["packages"]!.ToDictionary(p=>p["world"]!.Value<string>()!,p=>p,StringComparer.OrdinalIgnoreCase);
  var meshCache=new Dictionary<string,object>();
  foreach(var map in report["roster"]!){
   var id=map["id"]!.Value<string>()!;if(filter is not null&&!id.Equals(filter,StringComparison.OrdinalIgnoreCase))continue;
   var root=map["root"]!.Value<string>()!;var queue=new Queue<string>();queue.Enqueue(root);
   var active=new HashSet<string>(StringComparer.OrdinalIgnoreCase);var rows=new List<object>();var errors=new List<object>();var meshes=new Dictionary<string,object>();var coverage=new List<object>();var brushes=new List<object>();
   while(queue.TryDequeue(out var world)){
    if(!active.Add(world))continue;
    if(!packages.TryGetValue(world,out var p))throw new InvalidDataException("Missing portal-export dependency "+world);
    var exports=provider.LoadPackage("PortalWars/Content/"+world[6..]+".umap").GetExports().ToArray();
    foreach(var child in p["streaming"]!)queue.Enqueue(child["world"]!.Value<string>()!);
    var actors=exports.OfType<ULevel>().SelectMany(level=>level.Actors).Where(x=>x is not null).Select(x=>x!.Load()).Where(x=>x is not null).ToDictionary(x=>x!.GetPathName(),x=>x!);
    UObject? Actor(UObject obj){var seen=new HashSet<string>();UObject? current=obj;while(current is not null&&seen.Add(current.GetPathName())){if(actors.TryGetValue(current.GetPathName(),out var actor))return actor;current=current.Outer?.Object?.Value;}return null;}
    var components=exports.OfType<UPrimitiveComponent>().Where(c=>Actor(c) is not null).ToArray();
    var types=exports.GroupBy(o=>o.ExportType).ToDictionary(g=>g.Key,g=>g.Count());
    var modelComponents=exports.OfType<ULevel>().SelectMany(level=>level.ModelComponents).Select(x=>x.Load<UModelComponent>()).Where(x=>x is not null).Select(x=>x!).DistinctBy(x=>x.GetPathName()).ToArray();
    foreach(var component in components.OfType<UStaticMeshComponent>()){
     try{
      var actor=Actor(component)!;var mesh=component.GetLoadedStaticMesh();if(mesh is null)continue;
      var path=mesh.GetPathName().Split('.')[0];var mid=FeatureExporter.Id(path);
      if(!meshCache.TryGetValue(mid,out var metadata)){
       var file=Path.Combine(directory,"meshes",mid+".json");
       if(File.Exists(file)&&JObject.Parse(File.ReadAllText(file))["collisionLodPolicy"]?.Value<int>()==1)metadata=JObject.Parse(File.ReadAllText(file));
       else{
        var lods=mesh.RenderData?.LODs??throw new InvalidDataException("No mesh LODs");
        var requested=lods[Math.Clamp(mesh.LODForCollision,0,lods.Length-1)];
        var lod=requested.PositionVertexBuffer?.Verts.Length>0&&requested.IndexBuffer?.Buffer?.Length>0?requested:lods.FirstOrDefault(l=>l.PositionVertexBuffer?.Verts.Length>0&&l.IndexBuffer?.Buffer?.Length>0)??throw new InvalidDataException("No readable collision/render LOD");
        var verts=lod.PositionVertexBuffer!.Verts;var indices=lod.IndexBuffer!.Buffer!;
        if(verts.Any(v=>!float.IsFinite(v.X)||!float.IsFinite(v.Y)||!float.IsFinite(v.Z))||indices.Any(i=>i>=verts.Length))throw new InvalidDataException("Invalid mesh geometry");
        using(var writer=new BinaryWriter(File.Create(Path.Combine(directory,"meshes",mid+".bin")))){writer.Write(verts.Length);writer.Write(indices.Length);foreach(var v in verts){writer.Write(v.X);writer.Write(v.Y);writer.Write(v.Z);}foreach(var i in indices)writer.Write(i);}
        var body=mesh.BodySetup.Load();metadata=new{collisionLodPolicy=1,id=mid,path,vertices=verts.Length,triangles=indices.Length/3,body=body is null?null:JToken.FromObject(body),lod=Array.IndexOf(mesh.RenderData!.LODs!,lod),lodForCollision=mesh.LODForCollision};
        File.WriteAllText(file,JsonConvert.SerializeObject(metadata));
       }
       meshCache[mid]=metadata;
      }
      meshes[mid]=metadata;
      var portalRoot=actor.GetOrDefault<FPackageIndex>("Mesh")?.Load<USceneComponent>()??actor.GetOrDefault<FPackageIndex>("RootComponent")?.Load<USceneComponent>();
      rows.Add(new {world,name=component.GetPathName(),actor=actor.GetPathName(),actorType=actor.ExportType,type=component.ExportType,mesh=mid,transform=component.GetAbsoluteTransform(),instances=component is UInstancedStaticMeshComponent ism?ism.PerInstanceSMData:null,collision=component.GetOrDefault<object>("BodyInstance"),actorCollision=actor.GetOrDefault("bActorEnableCollision",true),visible=!component.GetOrDefault<bool>("bHiddenInGame"),portalRoot=portalRoot?.GetPathName()==component.GetPathName(),editorOnly=component.GetOrDefault("bIsEditorOnly",false),deformed=Spline(component,mesh)});
     }catch(Exception e){errors.Add(new{world,component=component.GetPathName(),error=e.Message});}
    }
    var terrainComponents=new List<object>();var terrainMeshes=new List<object>();var terrainErrors=new List<object>();
    TerrainExporter.Add(exports,world,directory,terrainComponents,terrainMeshes,terrainErrors);errors.AddRange(terrainErrors);
    foreach(var meta in terrainMeshes){var m=JObject.FromObject(meta);meshes[m["id"]!.Value<string>()!]=meta;}
    foreach(var component in terrainComponents)rows.Add(JObject.FromObject(component));
    foreach(var component in components.OfType<UBrushComponent>()){
     try{
      var actor=Actor(component)!;var body=component.GetBodySetup();
      if(body is null&&component.GetBrush()?.Points is {Length:>0})throw new InvalidDataException("Brush geometry has no readable body setup");
      brushes.Add(new{world,name=component.GetPathName(),actor=actor.GetPathName(),type=actor.ExportType,transform=component.GetAbsoluteTransform(),collision=component.GetOrDefault<object>("BodyInstance"),body=body is null?null:JToken.FromObject(body),actorCollision=actor.GetOrDefault("bActorEnableCollision",true),empty=body is null});
     }catch(Exception e){errors.Add(new{world,brush=component.GetPathName(),error=e.Message});}
    }
    foreach(var component in modelComponents){
     try{
      var model=component.Model.Load<UModel>()??throw new InvalidDataException("Missing BSP model");
      var vertices=model.Points;var indices=new List<uint>();
      foreach(var ni in component.Nodes){
       if(ni>=model.Nodes.Length)throw new InvalidDataException("BSP node out of range");
       var node=model.Nodes[ni];if(node.NumVertices<3)continue;
       if(node.iVertPool<0||node.iVertPool+node.NumVertices>model.Verts.Length)throw new InvalidDataException("BSP vertex pool unavailable");
       for(int k=1;k+1<node.NumVertices;k++)foreach(var j in new[]{0,k,k+1})indices.Add((uint)model.Verts[node.iVertPool+j].pVertex);
      }
      if(indices.Any(i=>i>=vertices.Length))throw new InvalidDataException("BSP point out of range");
      if(indices.Count>0){
       var mid=FeatureExporter.Id(component.GetPathName()+":bsp-v1");
       using(var w=new BinaryWriter(File.Create(Path.Combine(directory,"meshes",mid+".bin")))){w.Write(vertices.Length);w.Write(indices.Count);foreach(var v in vertices){w.Write(v.X);w.Write(v.Y);w.Write(v.Z);}foreach(var i in indices)w.Write(i);}
       meshes[mid]=new{id=mid,path=component.GetPathName(),vertices=vertices.Length,triangles=indices.Count/3,body=(object?)null,bsp=true};
       rows.Add(new{world,name=component.GetPathName(),actor=(string?)null,type="BspModel",mesh=mid,transform=component.GetAbsoluteTransform(),instances=(object?)null,collision=component.GetOrDefault<object>("BodyInstance"),actorCollision=true,editorOnly=false,portalRoot=false});
      }
     }catch(Exception e){errors.Add(new{world,bsp=component.GetPathName(),error=e.Message});}
    }
    var otherPrimitives=new List<object>();
    foreach(var c in components.Where(c=>c is not UStaticMeshComponent&&c is not UBrushComponent&&!c.ExportType.Contains("Landscape"))){
     try{var actor=Actor(c)!;otherPrimitives.Add(new{name=c.GetPathName(),actor=actor.GetPathName(),actorType=actor.ExportType,actorAncestry=Ancestry(actor),type=c.ExportType,transform=c.GetAbsoluteTransform(),collision=c.GetOrDefault<object>("BodyInstance"),actorCollision=actor.GetOrDefault("bActorEnableCollision",true),editorOnly=c.GetOrDefault("bIsEditorOnly",false),properties=JObject.FromObject(c)["Properties"],
      boxExtent=c.GetOrDefault("BoxExtent",new FVector(32,32,32)),sphereRadius=c.GetOrDefault("SphereRadius",32f),capsuleRadius=c.GetOrDefault("CapsuleRadius",22f),capsuleHalfHeight=c.GetOrDefault("CapsuleHalfHeight",44f),skeletal=Skeletal(c)});}
     catch(Exception e){errors.Add(new{world,primitive=c.GetPathName(),error=e.Message});}
    }
    coverage.Add(new {world,types,primitiveComponents=components.Length,staticMeshes=components.OfType<UStaticMeshComponent>().Count(),modelComponents=modelComponents.Length,streaming=exports.Where(o=>o.ExportType.StartsWith("LevelStreaming")).Select(o=>JObject.FromObject(o)).ToArray(),otherPrimitives,unsupportedPrimitives=components.Where(c=>c.ExportType.Contains("ProceduralMesh")).Select(c=>new{name=c.GetPathName(),type=c.ExportType,collision=c.GetOrDefault<object>("BodyInstance")}).ToArray()});
   }
   File.WriteAllText(Path.Combine(directory,id+".json"),JsonConvert.SerializeObject(new {version=3,engine="GAME_UE4_27",executableSha256,mapId=id,root,packages=active,components=rows,meshes=meshes.Values,blockingVolumes=brushes,coverage,errors,diagnostics=DiagnosticSink.Events},Formatting.None));
   Console.WriteLine(JsonConvert.SerializeObject(new{mapId=id,packages=active.Count,components=rows.Count,meshes=meshes.Count,brushes=brushes.Count,errors=errors.Count}));
  }
 }
}
