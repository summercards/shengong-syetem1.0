# -*- coding: utf-8 -*-
"""
P6-2: 版本发布脚本
"""

import os
import json
import shutil
import datetime
from pathlib import Path


def create_release(version: str = "3.1.0"):
    """创建发布版本"""
    
    base_dir = Path(r"I:\项目\神工系统")
    artifacts_dir = base_dir / "artifacts"
    
    # 创建发布目录
    release_name = f"shengong_v{version}_{datetime.datetime.now().strftime('%Y%m%d')}"
    release_dir = artifacts_dir / release_name
    release_dir.mkdir(parents=True, exist_ok=True)
    
    print(f"创建发布版本: {version}")
    print(f"发布目录: {release_dir}")
    
    # 需要打包的文件/目录
    items_to_copy = [
        "src",
        "config",
        "data",
        "docs",
        "version.py",
        "requirements.txt",
        "setup.bat",
        "README.md"
    ]
    
    print("\n打包文件:")
    for item in items_to_copy:
        src = base_dir / item
        if src.exists():
            dst = release_dir / item
            if src.is_dir():
                shutil.copytree(src, dst, dirs_exist_ok=True)
            else:
                shutil.copy2(src, dst)
            print(f"  [OK] {item}")
        else:
            print(f"  [SKIP] {item} (不存在)")
    
    # 创建发布信息
    release_info = {
        "version": version,
        "release_date": datetime.datetime.now().isoformat(),
        "files": items_to_copy,
        "status": "stable"
    }
    
    with open(release_dir / "release_info.json", "w", encoding="utf-8") as f:
        json.dump(release_info, f, ensure_ascii=False, indent=2)
    
    print(f"\n[DONE] 发布版本创建完成: {release_dir}")
    
    return release_dir


def main():
    print("=" * 50)
    print("神工系统 V3.1 - 版本发布")
    print("=" * 50)
    print()
    
    version = "3.1.0"
    create_release(version)
    
    print("\n" + "=" * 50)
    print("版本发布完成!")
    print("=" * 50)


if __name__ == "__main__":
    main()
