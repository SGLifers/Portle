"""CloudFormation definitions for the private clue pipeline."""
def ref(name):return {'Ref':name}
def arn(name):return {'Fn::GetAtt':[name,'Arn']}

def storage_template():
    return {'AWSTemplateFormatVersion':'2010-09-09','Resources':{
        'Artifacts':{'Type':'AWS::S3::Bucket','DeletionPolicy':'Retain','UpdateReplacePolicy':'Retain','Properties':{
            'VersioningConfiguration':{'Status':'Enabled'},
            'BucketEncryption':{'ServerSideEncryptionConfiguration':[{'ServerSideEncryptionByDefault':{'SSEAlgorithm':'AES256'}}]},
            'PublicAccessBlockConfiguration':dict(BlockPublicAcls=True,IgnorePublicAcls=True,BlockPublicPolicy=True,RestrictPublicBuckets=True)}},
        'BucketPolicy':{'Type':'AWS::S3::BucketPolicy','Properties':{'Bucket':ref('Artifacts'),'PolicyDocument':{'Version':'2012-10-17','Statement':[{
            'Effect':'Deny','Principal':'*','Action':'s3:*','Resource':[arn('Artifacts'),{'Fn::Sub':'${Artifacts.Arn}/*'}],'Condition':{'Bool':{'aws:SecureTransport':'false'}}}]}}}},
        'Outputs':{'Bucket':{'Value':ref('Artifacts')}}}

def pipeline_template(bucket,code_key,zone):
    resources={};bucket_arn='arn:aws:s3:::'+bucket
    def role(name,statements,service='lambda.amazonaws.com'):
        resources[name]={'Type':'AWS::IAM::Role','Properties':{'AssumeRolePolicyDocument':{'Version':'2012-10-17','Statement':[{'Effect':'Allow','Principal':{'Service':service},'Action':'sts:AssumeRole'}]},'Policies':[{'PolicyName':'PipelineAccess','PolicyDocument':{'Version':'2012-10-17','Statement':statements}}]}}
    def allow(action,resource,**kw):return dict(Effect='Allow',Action=action,Resource=resource,**kw)
    def objects(prefixes):return [bucket_arn+'/'+p+'/*' for p in prefixes]
    logs=allow(['logs:CreateLogStream','logs:PutLogEvents'],{'Fn::Sub':'arn:${AWS::Partition}:logs:${AWS::Region}:${AWS::AccountId}:log-group:/aws/lambda/portle-clues-*:*'})
    metrics=allow('cloudwatch:PutMetricData','*',Condition={'StringEquals':{'cloudwatch:namespace':'PortleClues'}})
    resources['DeadLetters']={'Type':'AWS::SQS::Queue','Properties':{'MessageRetentionPeriod':1209600,'SqsManagedSseEnabled':True}}
    resources['Jobs']={'Type':'AWS::SQS::Queue','Properties':{'VisibilityTimeout':1080,'MessageRetentionPeriod':1209600,'SqsManagedSseEnabled':True,'RedrivePolicy':{'deadLetterTargetArn':arn('DeadLetters'),'maxReceiveCount':3}}}
    # S3 requires ListBucket permission to distinguish a missing object (404)
    # from an unreadable object (403), including the initial empty buffer.
    def missing(prefixes):return allow('s3:ListBucket',bucket_arn)
    role('RenderRole',[logs,metrics,missing(['config','plans','scenes','ready','frozen']),allow('s3:GetObject',objects(['config','plans','scenes','ready','frozen'])),allow('s3:PutObject',objects(['plans','images','ready','frozen'])),allow(['sqs:SendMessage','sqs:ReceiveMessage','sqs:DeleteMessage','sqs:GetQueueAttributes'],arn('Jobs'))])
    role('SyncRole',[logs,metrics,missing(['config','ready','frozen','images']),allow('s3:GetObject',objects(['config','ready','frozen','images'])),allow('s3:PutObject',objects(['health']))])
    resources['Alerts']={'Type':'AWS::SNS::Topic','Properties':{'DisplayName':'Portle clue pipeline alerts'}}
    for name,role_name,memory,timeout,reserved in [('Worker','RenderRole',2048,180,2),('Coordinator','RenderRole',256,120,1),('Sync','SyncRole',256,60,2)]:
        function='portle-clues-'+name.lower()
        resources[name+'Log']={'Type':'AWS::Logs::LogGroup','Properties':{'LogGroupName':'/aws/lambda/'+function,'RetentionInDays':14}}
        env={'BUCKET':bucket,'PIPELINE_NAME':'portle'}
        if name=='Coordinator':env['QUEUE_URL']=ref('Jobs')
        if name=='Sync':env['SYNC_TOKEN']=ref('SyncToken')
        resources[name]={'Type':'AWS::Lambda::Function','DependsOn':name+'Log','Properties':{
            'FunctionName':function,'Runtime':'nodejs22.x','Handler':'handler.handler','Role':arn(role_name),'MemorySize':memory,'Timeout':timeout,
            'ReservedConcurrentExecutions':reserved,'EphemeralStorage':{'Size':1024},'Architectures':['x86_64'],
            'Code':{'S3Bucket':bucket,'S3Key':code_key},'Environment':{'Variables':env}}}
    resources['JobConsumer']={'Type':'AWS::Lambda::EventSourceMapping','Properties':{'FunctionName':ref('Worker'),'EventSourceArn':arn('Jobs'),'BatchSize':1,'FunctionResponseTypes':['ReportBatchItemFailures'],'ScalingConfig':{'MaximumConcurrency':2}}}
    resources['SyncUrl']={'Type':'AWS::Lambda::Url','Properties':{'TargetFunctionArn':arn('Sync'),'AuthType':'NONE'}}
    resources['UrlPermission']={'Type':'AWS::Lambda::Permission','Properties':{'FunctionName':ref('Sync'),'Action':'lambda:InvokeFunctionUrl','Principal':'*','FunctionUrlAuthType':'NONE'}}
    resources['InvokePermission']={'Type':'AWS::Lambda::Permission','Properties':{'FunctionName':ref('Sync'),'Action':'lambda:InvokeFunction','Principal':'*','InvokedViaFunctionUrl':True}}
    role('ScheduleRole',[allow('lambda:InvokeFunction',arn('Coordinator'))],'scheduler.amazonaws.com')
    for name,expression in [('Daily','cron(0 6 * * ? *)'),('Health','rate(1 hour)')]:
        resources[name+'Schedule']={'Type':'AWS::Scheduler::Schedule','Properties':{'Name':'portle-clues-'+name.lower(),'ScheduleExpression':expression,'ScheduleExpressionTimezone':zone,'FlexibleTimeWindow':{'Mode':'OFF'},'State':'ENABLED','Target':{'Arn':arn('Coordinator'),'RoleArn':arn('ScheduleRole'),'Input':'{}','RetryPolicy':{'MaximumEventAgeInSeconds':3600,'MaximumRetryAttempts':2}}}}
    for metric_name in ['ProducerReadyDays','HostReadyDays']:
        for severity,threshold in [('Warning',7),('Urgent',3)]:
            name=metric_name+severity
            resources[name]={'Type':'AWS::CloudWatch::Alarm','Properties':{'AlarmName':'portle-clues-'+name,'Namespace':'PortleClues','MetricName':metric_name,'Dimensions':[{'Name':'Pipeline','Value':'portle'}],'Statistic':'Minimum','Period':3600,'EvaluationPeriods':2,'Threshold':threshold,'ComparisonOperator':'LessThanThreshold','TreatMissingData':'breaching','AlarmActions':[ref('Alerts')]}}
    resources['RenderErrors']={'Type':'AWS::CloudWatch::Alarm','Properties':{'AlarmName':'portle-clues-render-errors','Namespace':'PortleClues','MetricName':'RenderFailures','Dimensions':[{'Name':'Pipeline','Value':'portle'}],'Statistic':'Sum','Period':300,'EvaluationPeriods':1,'Threshold':0,'ComparisonOperator':'GreaterThanThreshold','TreatMissingData':'notBreaching','AlarmActions':[ref('Alerts')]}}
    resources['DeadLetterAlarm']={'Type':'AWS::CloudWatch::Alarm','Properties':{'AlarmName':'portle-clues-dead-letters','Namespace':'AWS/SQS','MetricName':'ApproximateNumberOfMessagesVisible','Dimensions':[{'Name':'QueueName','Value':{'Fn::GetAtt':['DeadLetters','QueueName']}}],'Statistic':'Maximum','Period':300,'EvaluationPeriods':1,'Threshold':0,'ComparisonOperator':'GreaterThanThreshold','TreatMissingData':'notBreaching','AlarmActions':[ref('Alerts')]}}
    return {'AWSTemplateFormatVersion':'2010-09-09','Parameters':{'SyncToken':{'Type':'String','NoEcho':True,'MinLength':32}},'Resources':resources,'Outputs':{'SyncUrl':{'Value':{'Fn::GetAtt':['SyncUrl','FunctionUrl']}},'AlertsTopic':{'Value':ref('Alerts')},'JobsUrl':{'Value':ref('Jobs')},'DeadLettersUrl':{'Value':ref('DeadLetters')}}}
