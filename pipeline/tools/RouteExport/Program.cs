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
FeatureExporter.Run(provider,args[1],args[2]);
