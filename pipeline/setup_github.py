"""Grant this repository's main branch scoped, short-lived renderer deployment access."""
import argparse
import json
from pathlib import Path
import boto3
from botocore.exceptions import ClientError

def main():
    p=argparse.ArgumentParser();p.add_argument('--profile');p.add_argument('--region',default='us-east-1');a=p.parse_args()
    session=boto3.Session(profile_name=a.profile,region_name=a.region);iam=session.client('iam');account=session.client('sts').get_caller_identity()['Account']
    provider=f'arn:aws:iam::{account}:oidc-provider/token.actions.githubusercontent.com'
    if provider not in [p['Arn'] for p in iam.list_open_id_connect_providers()['OpenIDConnectProviderList']]:
        iam.create_open_id_connect_provider(Url='https://token.actions.githubusercontent.com',ClientIDList=['sts.amazonaws.com'])
    # This repository's actual GitHub token includes immutable owner/repository
    # IDs. Match the observed CloudTrail subject exactly, including the branch.
    subject='repo:SGLifers@324212136/Portle@1448937615:ref:refs/heads/main'
    trust={'Version':'2012-10-17','Statement':[{'Effect':'Allow','Principal':{'Federated':provider},'Action':'sts:AssumeRoleWithWebIdentity','Condition':{'StringEquals':{'token.actions.githubusercontent.com:aud':'sts.amazonaws.com','token.actions.githubusercontent.com:sub':subject}}}]}
    name='portle-clues-renderer-deploy'
    try:iam.create_role(RoleName=name,AssumeRolePolicyDocument=json.dumps(trust),Description='Only SGLifers/Portle main may deploy the clue pipeline',MaxSessionDuration=3600)
    except ClientError as e:
        if e.response['Error']['Code']!='EntityAlreadyExists':raise
        iam.update_assume_role_policy(RoleName=name,PolicyDocument=json.dumps(trust))
    deployment=json.loads((Path(__file__).resolve().parents[1]/'.local/pipeline/deployment.json').read_text());bucket=deployment['bucket']
    prefix=f'arn:aws:';region=a.region
    def statement(actions,resources,**kwargs):return dict(Effect='Allow',Action=actions,Resource=resources,**kwargs)
    policy={'Version':'2012-10-17','Statement':[
        statement(['cloudformation:DescribeStacks','cloudformation:DescribeStackEvents','cloudformation:GetTemplate','cloudformation:CreateStack','cloudformation:UpdateStack'],f'arn:aws:cloudformation:{region}:{account}:stack/PortleClues*/*'),
        statement(['s3:GetObject','s3:PutObject','s3:GetObjectVersion','s3:ListBucket','s3:GetBucketLocation'],[f'arn:aws:s3:::{bucket}',f'arn:aws:s3:::{bucket}/*']),
        statement(['lambda:*'],f'arn:aws:lambda:{region}:{account}:function:portle-clues-*'),
        statement(['lambda:CreateEventSourceMapping','lambda:UpdateEventSourceMapping','lambda:GetEventSourceMapping','lambda:ListEventSourceMappings','lambda:TagResource'],['*'],Condition={'StringLikeIfExists':{'lambda:FunctionArn':f'arn:aws:lambda:{region}:{account}:function:portle-clues-*'}}),
        statement(['iam:GetRole','iam:GetRolePolicy','iam:PutRolePolicy','iam:DeleteRolePolicy','iam:TagRole','iam:ListRolePolicies','iam:ListAttachedRolePolicies','iam:CreateRole','iam:DeleteRole','iam:UpdateAssumeRolePolicy'],f'arn:aws:iam::{account}:role/PortleCluesPipeline-*'),
        statement('iam:PassRole',f'arn:aws:iam::{account}:role/PortleCluesPipeline-*',Condition={'StringEquals':{'iam:PassedToService':['lambda.amazonaws.com','scheduler.amazonaws.com']}}),
        statement(['sqs:*'],f'arn:aws:sqs:{region}:{account}:PortleCluesPipeline-*'),
        statement(['sns:GetTopicAttributes','sns:SetTopicAttributes','sns:ListSubscriptionsByTopic','sns:TagResource'],f'arn:aws:sns:{region}:{account}:PortleCluesPipeline-*'),
        statement(['scheduler:*'],f'arn:aws:scheduler:{region}:{account}:schedule/default/portle-clues-*'),
        statement(['logs:CreateLogGroup','logs:PutRetentionPolicy','logs:DescribeLogGroups','logs:TagResource','logs:ListTagsForResource'],f'arn:aws:logs:{region}:{account}:log-group:/aws/lambda/portle-clues-*'),
        statement(['cloudwatch:PutMetricAlarm','cloudwatch:DescribeAlarms','cloudwatch:DeleteAlarms','cloudwatch:TagResource'],f'arn:aws:cloudwatch:{region}:{account}:alarm:portle-clues-*'),
    ]}
    iam.put_role_policy(RoleName=name,PolicyName='ScopedCluePipelineDeployment',PolicyDocument=json.dumps(policy))
    print('GitHub renderer deploy role:',f'arn:aws:iam::{account}:role/{name}')

if __name__=='__main__':main()
