#!/usr/bin/env python3
"""
Simple Google Drive OAuth2 authentication using automatic browser flow.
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
    """Initialize OAuth2 authentication."""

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
            print("准备打开浏览器进行授权...")
            print("="*70)
            print("\n重要提示:")
            print("1. 如果看到'Google hasn't verified this app'警告")
            print("   点击'Advanced' -> 'Go to [App Name] (unsafe)'")
            print("2. 选择你的Google账户")
            print("3. 点击'Allow'授权")
            print("4. 完成后浏览器会显示成功消息或跳转")
            print("\n如果遇到错误，请确保:")
            print("• 你的Gmail已添加为测试用户")
            print("• 访问: https://console.cloud.google.com/apis/credentials/consent")
            print("="*70 + "\n")

            print("正在打开浏览器...\n")

            try:
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(CREDENTIALS_FILE), SCOPES)

                # Try different ports to avoid conflicts
                ports_to_try = [8080, 8081, 8082, 0]

                for port in ports_to_try:
                    try:
                        print(f"\n尝试使用端口 {port if port != 0 else '自动选择'}...")
                        creds = flow.run_local_server(
                            port=port,
                            open_browser=True,
                            success_message='授权成功！你现在可以关闭这个窗口了。',
                            authorization_prompt_message='如果浏览器没有自动打开，请复制上面的URL到浏览器中打开。'
                        )
                        print("\n✅ 授权成功！")
                        break
                    except OSError as oe:
                        if port == 0:  # Last attempt failed
                            raise
                        print(f"端口 {port} 不可用，尝试下一个...")
                        continue

            except Exception as e:
                print(f"\n❌ 认证失败: {e}")
                print("\n可能的原因:")
                print("1. 你的Gmail账号未添加为测试用户")
                print("2. OAuth同意屏幕配置不完整")
                print("3. 防火墙阻止了本地服务器")
                print("\n请访问: https://console.cloud.google.com/apis/credentials/consent")
                print("确保在'Test users'部分添加了你的Gmail账号\n")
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
