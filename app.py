import os
import json

from mcp.server.fastmcp import FastMCP
from notion_client import Client

token = os.environ.get("NOTION_TOKEN")
if not token:
    raise RuntimeError("请在魔搭环境变量里配置 NOTION_TOKEN")

notion = Client(auth=token)
mcp = FastMCP("Notion MCP Server")


@mcp.tool()
def search_notion(query: str = "") -> str:
    """搜索 Notion 里的页面和数据库，query 可以为空"""
    results = notion.search(query=query)["results"] if query else notion.search()["results"]
    return json.dumps(results[:10], ensure_ascii=False, indent=2)


@mcp.tool()
def retrieve_object(object_id: str) -> str:
    """根据页面/数据库 ID 获取内容"""
    try:
        return json.dumps(notion.pages.retrieve(object_id), ensure_ascii=False, indent=2)
    except Exception:
        try:
            return json.dumps(notion.databases.retrieve(object_id), ensure_ascii=False, indent=2)
        except Exception as e:
            return json.dumps({"error": str(e)})


@mcp.tool()
def query_database(database_id: str, filter_json: str = "{}") -> str:
    """查询 Notion 数据库"""
    filter_obj = json.loads(filter_json)
    kwargs = {"filter": filter_obj} if filter_obj else {}
    results = notion.databases.query(database_id=database_id, **kwargs)["results"]
    return json.dumps(results[:20], ensure_ascii=False, indent=2)


@mcp.tool()
def create_database_page(database_id: str, title: str, properties_json: str = "{}") -> str:
    """在数据库里创建页面"""
    properties = {"title": {"title": [{"text": {"content": title}}]}}
    properties.update(json.loads(properties_json))
    page = notion.pages.create(parent={"database_id": database_id}, properties=properties)
    return json.dumps(page, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    port = int(os.getenv("PORT", "7860"))
    mcp.run(transport="sse", host="0.0.0.0", port=port)

