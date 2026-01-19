# remote-credentials

A Python library for integrating applications with a Token Vending Machine (TVM). Instead of storing sensitive credentials directly in your application, this library fetches temporary access tokens from a remote webhook and caches them locally.

## Overview

This library allows you to connect to cloud services without having direct access to the underlying credentials. The application only needs to know the webhook URL — the actual credentials (`client_id`, `client_secret`, service account keys, refresh tokens, etc.) remain centralized in the TVM.

### How it works

1. Your application calls `get_token()` or uses one of the SDK adapters
2. The library checks if there's a valid token in the local cache
3. If the token is missing or expired, it calls the webhook to obtain a new one
4. For OAuth2 tokens, the TVM handles the token refresh (exchanging refresh tokens for new access tokens)
5. The library caches the token locally to avoid unnecessary webhook calls

### Key characteristics

- **No credentials in application code**: In OAuth2, the application never sees `client_id`, `client_secret`, service account JSON files, or long-lived API keys. It only receives short-lived access tokens.

- **Automatic token refresh**: When using OAuth2 tokens with expiration, the library detects when a token is about to expire (configurable via `skew` parameter) and automatically requests a new one from the webhook.

- **Centralized credential management**: All sensitive credentials remain in the TVM. When you need to rotate a credential, you update it once in the TVM — all applications using that credential continue working without any changes.

- **Local caching**: To avoid calling the webhook on every request, tokens are cached locally in SQLite. This is optional but helps reduce latency and load on the TVM.

### Example use cases

This library can be used with any webhook that returns access tokens. Some examples of systems that could serve as a TVM:

- **N8N**: A workflow automation tool that can store credentials and expose them via webhooks. You can create a workflow that receives a request and returns the access token from a configured credential.

- **HashiCorp Vault**: A secrets management system with built-in support for dynamic secrets and token generation.

- **AWS Secrets Manager** with a Lambda function: Store credentials in Secrets Manager and create a Lambda (behind API Gateway) that retrieves and returns them.

- **Custom internal services**: Any internal API that manages credentials and can return access tokens on demand.

## Installation

```bash
# Basic
pip install git+https://github.com/eduresser/remote-credentials.git

# With Google support
pip install "remote-credentials[google] @ git+https://github.com/eduresser/remote-credentials.git"

# With Azure support
pip install "remote-credentials[azure] @ git+https://github.com/eduresser/remote-credentials.git"

# Full
pip install "remote-credentials[all] @ git+https://github.com/eduresser/remote-credentials.git"
```

## Usage

You can obtain credentials in two ways:

1. **`request_config`**: A dictionary with parameters for `requests.request()` (method, url, headers, json, data, etc.)
2. **`fetch_func`**: A custom function that returns a dict with `access_token` and `exp`

### Basic (OpenAI, requests, etc.)

#### Using request_config

```python
from remote_credentials import RemoteTokenProvider

provider = RemoteTokenProvider(
    request_config={
        "method": "GET",
        "url": "<your-webhook-url>",
        "headers": {"Authorization": "Bearer secret"},
    },
    cache_key="openai",
)

token = provider.get_token()
```

#### Using fetch_func

```python
from remote_credentials import RemoteTokenProvider

def my_custom_fetch():
    # Your custom logic here
    return {"access_token": "...", "exp": 1234567890}

provider = RemoteTokenProvider(
    fetch_func=my_custom_fetch,
    cache_key="custom_api",
)

token = provider.get_token()
```

### Google Cloud

```python
from remote_credentials.adapters.google import GoogleRemoteCredentials
from google.cloud import bigquery

creds = GoogleRemoteCredentials(
    request_config={
        "method": "GET",
        "url": "<your-webhook-url>",
        "headers": {"Authorization": "Bearer secret"},
    },
    cache_key="bigquery",
)

client = bigquery.Client(credentials=creds)
```

### Azure / Microsoft Graph

```python
from remote_credentials.adapters.azure import AzureRemoteCredentials
from msgraph import GraphServiceClient

creds = AzureRemoteCredentials(
    request_config={
        "method": "GET",
        "url": "<your-webhook-url>",
        "headers": {"Authorization": "Bearer secret"},
    },
    cache_key="msgraph",
)

client = GraphServiceClient(credentials=creds)
```

### POST Request with Payload

```python
from remote_credentials import RemoteTokenProvider

provider = RemoteTokenProvider(
    request_config={
        "method": "POST",
        "url": "<your-webhook-url>",
        "headers": {"Authorization": "Bearer secret"},
        "json": {"scope": "read write"},
    },
    cache_key="myapi",
)
```

## Webhook Response

The webhook must return JSON with the following fields:

```json
{
  "access_token": "...",
  "exp": 1234567890
}
```

The `exp` field is a Unix timestamp indicating when the token expires. It is optional for static tokens (no expiration). Additional fields may be present and will be ignored.

## Configuration

- `TOKEN_CACHE_DB`: Path to SQLite database for cache (default: `:memory:`)

Set this environment variable to persist the cache across application restarts:

```bash
export TOKEN_CACHE_DB=/path/to/cache.db
```
