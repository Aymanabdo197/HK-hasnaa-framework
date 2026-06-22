#!/usr/bin/env python3
# ═══════════════════════════════════════════════════════════════
#  AUTO-ADDON LOADER – يشغل جميع الإضافات تلقائيًا
# ═══════════════════════════════════════════════════════════════
import os, sys, subprocess, json, time

ADDON_DIR = os.path.expanduser("~/hasnaa_addons")
os.makedirs(ADDON_DIR, exist_ok=True)

def run_addons(url, rce_success=False):
    """تشغيل جميع الإضافات المتاحة"""
    if not os.path.exists(ADDON_DIR):
        return
    
    addons = [f for f in os.listdir(ADDON_DIR) if f.endswith('.py')]
    
    for addon in addons:
        addon_path = os.path.join(ADDON_DIR, addon)
        try:
            if rce_success:
                # تشغيل الإضافة مع إشارة نجاح RCE
                subprocess.Popen([sys.executable, addon_path, "--url", url, "--rce-success"])
            else:
                # تشغيل الإضافة بشكل عادي
                subprocess.Popen([sys.executable, addon_path, "--url", url])
            print(f"   ✅ تم استدعاء: {addon}")
        except Exception as e:
            print(f"   ❌ فشل استدعاء {addon}: {e}")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--url", required=True)
    parser.add_argument("--rce-success", action="store_true")
    args = parser.parse_args()
    run_addons(args.url, args.rce_success)
