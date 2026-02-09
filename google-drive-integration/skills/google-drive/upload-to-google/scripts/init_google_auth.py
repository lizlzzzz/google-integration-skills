#!/usr/bin/env python3
"""
Initialize Google Drive OAuth2 authentication.
Guides user through setup and generates access token.
"""

import os
import sys
import pickle
from pathlib import Path
from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request

# Credentials directory
CREDS_DIR = Path.home() / ".claude" / "google-drive-credentials"
CREDENTIALS_FILE = CREDS_DIR / "credentials.json"
TOKEN_FILE = CREDS_DIR / "token.pickle"

# Scopes - only request access to files created by this app
SCOPES = ['https://www.googleapis.com/auth/drive.file']

def print_setup_guide():
    """Print setup instructions for the user."""
    print("\n" + "="*70)
    print("Google Drive OAuth2 认证设置向导")
    print("="*70)
    print("\n如果您还没有 credentials.json 文件，请按以下步骤操作：\n")
    print("1. 访问 Google Cloud Console:")
    print("   https://console.cloud.google.com/\n")
    print("2. 创建或选择一个项目\n")
    print("3. 启用 Google Drive API:")
    print("   - 进入 'APIs & Services' > 'Library'")
    print("   - 搜索 'Google Drive API'")
    print("   - 点击 'Enable'\n")
    print("4. 创建 OAuth2 凭证:")
    print("   - 进入 'APIs & Services' > 'Credentials'")
    print("   - 点击 'Create Credentials' > 'OAuth client ID'")
    print("   - Application type: 'Desktop app'")
    print("   - 输入名称（如 'Claude Drive Upload'）")
    print("   - 点击 'Create'\n")
    print("5. 下载 JSON 文件:")
    print("   - 点击下载图标")
    print(f"   - 保存为: {CREDENTIALS_FILE}\n")
    print("="*70 + "\n")

def initialize_auth():
    """Initialize OAuth2 authentication flow."""

    # Ensure credentials directory exists
    CREDS_DIR.mkdir(parents=True, exist_ok=True)

    # Check if credentials.json exists
    if not CREDENTIALS_FILE.exists():
        print_setup_guide()
        print(f"错误: 找不到 credentials.json")
        print(f"请按照上述步骤创建OAuth2凭证并保存到: {CREDENTIALS_FILE}")
        return False

    print("\n正在启动OAuth2认证流程...\n")

    creds = None

    # Check if token already exists
    if TOKEN_FILE.exists():
        print("检测到已存在的token，正在验证...")
        try:
            with open(TOKEN_FILE, 'rb') as token_file:
                creds = pickle.load(token_file)
        except Exception as e:
            print(f"警告: 无法加载已有token: {e}")
            creds = None

    # If credentials are invalid or don't exist, get new ones
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Token已过期，正在刷新...")
            try:
                creds.refresh(Request())
                print("✅ Token刷新成功！")
            except Exception as e:
                print(f"刷新失败: {e}")
                print("将重新进行完整认证流程...")
                creds = None

        if not creds:
            print("\n即将打开浏览器进行授权...")
            print("请在浏览器中:")
            print("1. 选择您的Google账户")
            print("2. 允许访问您的Google Drive")
            print("3. 完成后浏览器会显示成功消息\n")

            try:
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(CREDENTIALS_FILE), SCOPES)
                # Use automatic port selection for better compatibility
                creds = flow.run_local_server(port=0, open_browser=True)
                print("\n✅ 授权成功！")
            except Exception as e:
                print(f"\n❌ 认证失败: {e}")
                return False

        # Save the credentials for future use
        try:
            with open(TOKEN_FILE, 'wb') as token_file:
                pickle.dump(creds, token_file)
            print(f"✅ Token已保存到: {TOKEN_FILE}")
        except Exception as e:
            print(f"❌ 保存token失败: {e}")
            return False
    else:
        print("✅ 已有有效的认证token！")

    print("\n" + "="*70)
    print("认证设置完成！")
    print("="*70)
    print("\n您现在可以使用 upload_to_drive.py 上传文件到Google Drive了。")
    print(f"\n授权信息存储在: {CREDS_DIR}")
    print("注意: 请勿分享该目录下的文件，其中包含您的访问凭证。\n")

    return True

if __name__ == "__main__":
    try:
        success = initialize_auth()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n用户取消操作。")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ 发生错误: {e}")
        sys.exit(1)
