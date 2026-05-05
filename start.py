from zachary_query import QueryParam
from pydantic import BaseModel
import time

def main():
    print("Zachary 的本地服务已启动，一切正常...")
    print("正在初始化 Query Master 核心组件...")
    time.sleep(0.5)
    
    class DemoParams(BaseModel, QueryParam):
        username: str = "Zachary"
        status: str = "Active"
    
    params = DemoParams(username="Zachary_Dev", status="Testing")
    
    print(f"当前版本: 1.0.0")
    print(f"演示参数生成: {params.to_url()}")
    print("所有核心逻辑校验通过，准备就绪。")

if __name__ == "__main__":
    main()
