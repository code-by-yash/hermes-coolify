import os, sys, json
import boto3

output = {}
region = os.environ.get('AWS_REGION', 'eu-central-1')
client = boto3.client('bedrock', region_name=region)

try:
    res = client.list_inference_profiles(typeEquals='SYSTEM_DEFINED')
    summaries = res.get('inferenceProfileSummaries', [])
    output['profiles'] = [p['inferenceProfileId'] for p in summaries if 'claude' in p['inferenceProfileId'].lower() or 'nova' in p['inferenceProfileId'].lower()]
except Exception as e:
    output['profile_err'] = str(e)

# Test a small invocation using converse API
runtime = boto3.client('bedrock-runtime', region_name=region)
candidate_models = [
    'eu.anthropic.claude-sonnet-4-6',
    'eu.anthropic.claude-3-7-sonnet-20250219-v1:0',
    'eu.anthropic.claude-3-5-sonnet-20241022-v2:0',
    'anthropic.claude-sonnet-4-6',
    'eu.amazon.nova-micro-v1:0',
    'amazon.nova-micro-v1:0'
]

test_results = {}
for m in candidate_models:
    try:
        r = runtime.converse(
            modelId=m,
            messages=[{'role': 'user', 'content': [{'text': 'Hello, say test ok'}]}],
            inferenceConfig={'maxTokens': 10, 'temperature': 0.1}
        )
        reply = r['output']['message']['content'][0]['text']
        test_results[m] = {'status': 'OK', 'reply': reply}
        break # One successful test is enough
    except Exception as e:
        test_results[m] = {'status': 'FAIL', 'error': str(e)}

output['test_results'] = test_results
print(json.dumps(output, indent=2))
