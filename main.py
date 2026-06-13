import os
import sys

def main():
    print("=" * 50)
    print("           天奇AI命理师系统 (P0 启动器)")
    print("=" * 50)
    print("检测到当前环境: Python " + sys.version.split()[0])
    
    # 引导如何运行应用
    print("\n[启动选项]")
    print("1. 启动 Streamlit 本地管理后台: streamlit run src/app/streamlit_app.py")
    print("2. 初始化 SQLite 数据库与种子数据: python scripts/db_helper.py init && python scripts/db_helper.py load")
    print("3. 导出案例库 CSV: python scripts/db_helper.py export")
    print("\n建议运行: streamlit run src/app/streamlit_app.py 开启交互面板。")
    print("=" * 50)

if __name__ == '__main__':
    main()
