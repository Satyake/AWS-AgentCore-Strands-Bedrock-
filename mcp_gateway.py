
import httpx2
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client


async def test_gateway(tool_name=None, arguments=None, *, gateway_url, headers):

    async with httpx2.AsyncClient(
        headers=headers,
        timeout=60
    ) as http_client:

        async with streamable_http_client(
            gateway_url,
            http_client=http_client
        ) as (read, write):

            async with ClientSession(read, write) as session:

                await session.initialize()

                if tool_name is None:
                    tools = await session.list_tools()

                    for tool in tools.tools:
                        print("Tool:", tool.name)
                        print("Description:", tool.description)
                        print("-" * 60)

                    return tools

                return await session.call_tool(
                    tool_name,
                    arguments=arguments
                )
