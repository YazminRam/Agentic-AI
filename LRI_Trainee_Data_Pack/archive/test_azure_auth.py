from azure.identity import AzureCliCredential

credential = AzureCliCredential()

try:
    token = credential.get_token(
        "https://ai.azure.com/.default"
    )

    print("SUCCESS: Azure authentication is working!")

except Exception as error:
    print("Authentication failed:")
    print(error)