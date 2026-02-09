#!/usr/bin/env python3
"""
Initialize Google Drive OAuth2 authentication using manual authorization code.
This method works reliably for desktop apps without local server issues.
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

# Scopes
SCOPES = ['https://www.googleapis.com/auth/drive.file']

def initialize_auth():
    """Initialize OAuth2 authentication using manual code entry."""

    CREDS_DIR.mkdir(parents=True, exist_ok=True)

    if not CREDENTIALS_FILE.exists():
        print(f"错误: 找不到 credentials.json")
        return False

    print("\n正在启动OAuth2认证流程...\n")

    creds = None

    if TOKEN_FILE.exists():
        print("检测到已存在的token，正在验证...")
        try:
            with open(TOKEN_FILE, 'rb') as token_file:
                creds = pickle.load(token_file)
        except Exception as e:
            print(f"警告: 无法加载已有token: {e}")
            creds = None

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Token已过期，正在刷新...")
            try:
                creds.refresh(Request())
                print("✅ Token刷新成功！")
            except Exception as e:
                print(f"刷新失败: {e}")
                creds = None

        if not creds:
            print("\n" + "="*70)
            print("请按以下步骤完成授权:")
            print("="*70)
            print("\n1. 复制下面的URL到浏览器打开")
            print("2. 登录你的Google账户")
            print("3. 点击'继续'或'Go to app (unsafe)'（可能会显示未验证警告，点击继续即可）")
            print("4. 授权访问Google Drive")
            print("5. 浏览器会跳转到一个页面（可能显示无法访问）")
            print("6. 从浏览器地址栏复制完整的URL")
            print("7. 粘贴到下方\n")
            print("="*70 + "\n")

            try:
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(CREDENTIALS_FILE),
                    SCOPES,
                    redirect_uri='urn:ietf:wg:oauth:2.0:oob')

                auth_url, _ = flow.authorization_url(
                    access_type='offline',
                    include_granted_scopes='true',
                    prompt='consent'
                )

                print(f"授权URL:\n\n{auth_url}\n")
                print("="*70)

                # Get authorization code from user
                print("\n请输入授权后浏览器显示的授权码")
                print("（如果浏览器显示错误页面，从地址栏复制'code='后面的内容）\n")

                auth_response = input("请粘贴完整的重定向URL或授权码: ").strip()

                # Extract code if full URL was provided
                if 'code=' in auth_response:
                    import urllib.parse
                    parsed = urllib.parse.urlparse(auth_response)
                    params = urllib.parse.parse_qs(parsed.query)
                    code = params.get('code', [None])[0]
                    if not code and parsed.fragment:
                        params = urllib.parse.parse_qs(parsed.fragment)
                        code = params.get('code', [None])[0]
                else:
                    code = auth_response

                if not code:
                    print("❌ 无法提取授权码")
                    return False

                flow.fetch_token(code=code)
                creds = flow.credentials

                print("\n✅ 授权成功！")
            except Exception as e:
                print(f"\n❌ 认证失败: {e}")
                import traceback
                traceback.print_exc()
                return False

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
    print("\n您现在可以上传文件到Google Drive了。\n")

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
        import traceback
        traceback.print_exc()
        sys.exit(1)
