import os, sys, json

output = {}

try:
    import boto3
    region = os.environ.get('AWS_REGION', 'eu-central-1')
    output['region'] = region
    output['token_len'] = len(os.environ.get('AWS_BEARER_TOKEN_BEDROCK', ''))

    # Initialize bedrock client
    client = boto3.client('bedrock', region_name=region)
    
    # 1. Inference Profiles
    try:
        profiles_res = client.list_inference_profiles(type='SYSTEM_DEFINED')
        profiles = profiles_res.get('inferenceProfileSummaries', [])
        output['total_profiles'] = len(profiles)
        output['eu_profiles'] = [p['inferenceProfileId'] for p in profiles if 'eu.' in p['inferenceProfileId']]
        output['us_profiles'] = [p['inferenceProfileId'] for p in profiles if 'us.' in p['inferenceProfileId']]
        output['global_profiles'] = [p['inferenceProfileId'] for p in profiles if 'global.' in p['inferenceProfileId']]
    except Exception as e:
        output['profiles_error'] = str(e)

    # 2. Foundation Models
    try:
        models_res = client.list_foundation_models()
        models = models_res.get('modelSummaries', [])
        output['total_models'] = len(models)
        output['claude_models'] = [m['modelId'] for m in models if 'claude' in m['modelId'].lower()]
        output['nova_models'] = [m['modelId'] for m in models if 'nova' in m['modelId'].lower()]
    except Exception as e:
        output['models_error'] = str(e)

except Exception as e:
    output['general_error'] = str(e)

print(json.dumps(output, indent=2))
with open('/opt/data/bedrock_inventory.json', 'w') as f:
    json.dump(output, f, indent=2)
