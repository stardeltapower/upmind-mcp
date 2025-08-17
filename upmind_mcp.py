#!/tmp/upmind/upmind_mcp_venv/bin/python
"""
Upmind MCP Server
Provides structured functions for interacting with the Upmind API
"""

import json
import asyncio
import httpx
import os
from pathlib import Path
from typing import Dict, List, Optional, Any
from mcp.server.models import InitializationOptions
from mcp.server import NotificationOptions, Server
from mcp.types import Resource, Tool, TextContent, ImageContent, EmbeddedResource
import mcp.types as types
from pydantic import AnyUrl
import mcp.server.stdio

# Server configuration
server = Server("upmind-api")

# Global configuration
BASE_URL = "https://api.upmind.io/api"
API_KEY = os.getenv("UPMIND_API_KEY")
BRAND_ID = os.getenv("UPMIND_BRAND_ID")

if not API_KEY:
    raise Exception("UPMIND_API_KEY environment variable not set")
if not BRAND_ID:
    raise Exception("UPMIND_BRAND_ID environment variable not set")

class UpmindAPI:
    def __init__(self):
        self.client = httpx.AsyncClient()
        self.headers = {
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        }
    
    async def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Dict:
        """Make authenticated request to Upmind API"""
        url = f"{BASE_URL}{endpoint}"
        
        try:
            if method.upper() == "GET":
                response = await self.client.get(url, headers=self.headers)
            elif method.upper() == "POST":
                response = await self.client.post(url, headers=self.headers, json=data)
            elif method.upper() == "PUT":
                response = await self.client.put(url, headers=self.headers, json=data)
            elif method.upper() == "DELETE":
                response = await self.client.delete(url, headers=self.headers)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            return response.json()
        
        except httpx.HTTPStatusError as e:
            error_data = e.response.json() if e.response.content else {"error": str(e)}
            raise Exception(f"API Error {e.response.status_code}: {error_data}")
        except Exception as e:
            raise Exception(f"Request failed: {str(e)}")

# Initialize API client
api = UpmindAPI()

@server.list_tools()
async def handle_list_tools() -> List[Tool]:
    """List available Upmind API tools"""
    return [
        # Product tools
        Tool(
            name="list_products",
            description="List all products for the current brand",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        Tool(
            name="get_product",
            description="Get a specific product by ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_id": {"type": "string", "description": "Product ID"}
                },
                "required": ["product_id"]
            }
        ),
        Tool(
            name="create_product",
            description="Create a new product",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Product name"},
                    "category_id": {"type": "string", "description": "Category ID"},
                    "type": {"type": "integer", "description": "Product type (1=single, 2=bundle)", "default": 1},
                    "contract_type": {"type": "integer", "description": "Contract type", "default": 0},
                    "billing_cycle_months": {"type": "integer", "description": "Billing cycle in months", "default": 1},
                    "set_order_type": {"type": "integer", "description": "Order type", "default": 0},
                    "max_order_quantity": {"type": "integer", "description": "Max order quantity", "default": 0},
                    "min_order_quantity": {"type": "integer", "description": "Min order quantity", "default": 1},
                    "max_order_billing_cycle": {"type": "integer", "description": "Max billing cycle", "default": 0},
                    "description": {"type": "string", "description": "Product description", "default": ""}
                },
                "required": ["name", "category_id"]
            }
        ),
        Tool(
            name="update_product",
            description="Update an existing product",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_id": {"type": "string", "description": "Product ID"},
                    "name": {"type": "string", "description": "Product name"},
                    "category_id": {"type": "string", "description": "Category ID"},
                    "type": {"type": "integer", "description": "Product type (1=single, 2=bundle)"},
                    "contract_type": {"type": "integer", "description": "Contract type"},
                    "billing_cycle_months": {"type": "integer", "description": "Billing cycle in months"},
                    "description": {"type": "string", "description": "Product description"}
                },
                "required": ["product_id"]
            }
        ),
        Tool(
            name="delete_product",
            description="Delete a product by ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "product_id": {"type": "string", "description": "Product ID"}
                },
                "required": ["product_id"]
            }
        ),
        
        # Category tools
        Tool(
            name="list_categories",
            description="List all product categories for the current brand",
            inputSchema={
                "type": "object",
                "properties": {},
                "required": []
            }
        ),
        Tool(
            name="get_category",
            description="Get a specific category by ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "category_id": {"type": "string", "description": "Category ID"}
                },
                "required": ["category_id"]
            }
        ),
        Tool(
            name="create_category",
            description="Create a new product category",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Category name"},
                    "description": {"type": "string", "description": "Category description", "default": ""}
                },
                "required": ["name"]
            }
        ),
        Tool(
            name="update_category",
            description="Update an existing category",
            inputSchema={
                "type": "object",
                "properties": {
                    "category_id": {"type": "string", "description": "Category ID"},
                    "name": {"type": "string", "description": "Category name"},
                    "description": {"type": "string", "description": "Category description"}
                },
                "required": ["category_id"]
            }
        ),
        Tool(
            name="delete_category",
            description="Delete a category by ID",
            inputSchema={
                "type": "object",
                "properties": {
                    "category_id": {"type": "string", "description": "Category ID"}
                },
                "required": ["category_id"]
            }
        ),
        
        # Pricing tools
        Tool(
            name="set_product_pricing",
            description="Set pricing for a product in a pricelist",
            inputSchema={
                "type": "object",
                "properties": {
                    "pricelist_id": {"type": "string", "description": "Pricelist ID (default brand pricelist if not provided)"},
                    "product_id": {"type": "string", "description": "Product ID"},
                    "prices": {"type": "array", "description": "Array of price objects with billing_cycle_months, price, and currency_id"}
                },
                "required": ["product_id", "prices"]
            }
        ),
        Tool(
            name="get_product_pricing",
            description="Get pricing for a product from pricelist",
            inputSchema={
                "type": "object",
                "properties": {
                    "pricelist_id": {"type": "string", "description": "Pricelist ID (default brand pricelist if not provided)"},
                    "product_id": {"type": "string", "description": "Product ID"}
                },
                "required": ["product_id"]
            }
        ),
        
        # Bundle management tools
        Tool(
            name="add_products_to_bundle",
            description="Add products to a bundle/set",
            inputSchema={
                "type": "object",
                "properties": {
                    "bundle_id": {"type": "string", "description": "Bundle/set product ID"},
                    "products": {"type": "array", "description": "Array of product objects with product_id"}
                },
                "required": ["bundle_id", "products"]
            }
        ),
        Tool(
            name="remove_product_from_bundle",
            description="Remove a product from a bundle/set",
            inputSchema={
                "type": "object",
                "properties": {
                    "bundle_id": {"type": "string", "description": "Bundle/set product ID"},
                    "product_id": {"type": "string", "description": "Product ID to remove"}
                },
                "required": ["bundle_id", "product_id"]
            }
        ),
        
        # Bundle tools
        Tool(
            name="create_bundle",
            description="Create a product bundle (step 1: create bundle product, step 2: add products)",
            inputSchema={
                "type": "object",
                "properties": {
                    "name": {"type": "string", "description": "Bundle name"},
                    "category_id": {"type": "string", "description": "Category ID"},
                    "billing_cycle_months": {"type": "integer", "description": "Billing cycle", "default": 12},
                    "description": {"type": "string", "description": "Bundle description", "default": ""},
                    "hide_catalog": {"type": "boolean", "description": "Hide from catalogue", "default": true}
                },
                "required": ["name", "category_id"]
            }
        ),
        
        # Generic API endpoint access
        Tool(
            name="api_get",
            description="Make a GET request to any Upmind API endpoint",
            inputSchema={
                "type": "object",
                "properties": {
                    "endpoint": {"type": "string", "description": "API endpoint path (e.g., /admin/products)"}
                },
                "required": ["endpoint"]
            }
        ),
        Tool(
            name="api_post",
            description="Make a POST request to any Upmind API endpoint",
            inputSchema={
                "type": "object",
                "properties": {
                    "endpoint": {"type": "string", "description": "API endpoint path"},
                    "data": {"type": "object", "description": "JSON data to send"}
                },
                "required": ["endpoint", "data"]
            }
        ),
        Tool(
            name="api_put",
            description="Make a PUT request to any Upmind API endpoint",
            inputSchema={
                "type": "object",
                "properties": {
                    "endpoint": {"type": "string", "description": "API endpoint path"},
                    "data": {"type": "object", "description": "JSON data to send"}
                },
                "required": ["endpoint", "data"]
            }
        ),
        Tool(
            name="api_delete",
            description="Make a DELETE request to any Upmind API endpoint",
            inputSchema={
                "type": "object",
                "properties": {
                    "endpoint": {"type": "string", "description": "API endpoint path"}
                },
                "required": ["endpoint"]
            }
        ),
    ]

@server.call_tool()
async def handle_call_tool(name: str, arguments: Dict[str, Any]) -> List[types.TextContent]:
    """Handle tool calls"""
    
    try:
        # Product functions
        if name == "list_products":
            result = await api._make_request("GET", f"/admin/products?brand_id={BRAND_ID}")
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "get_product":
            product_id = arguments["product_id"]
            result = await api._make_request("GET", f"/admin/products/{product_id}")
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "create_product":
            payload = {
                "brand_id": BRAND_ID,
                "name": arguments["name"],
                "category_id": arguments["category_id"],
                "type": arguments.get("type", 1),
                "contract_type": arguments.get("contract_type", 0),
                "billing_cycle_months": arguments.get("billing_cycle_months", 1),
                "set_order_type": arguments.get("set_order_type", 0),
                "max_order_quantity": arguments.get("max_order_quantity", 0),
                "min_order_quantity": arguments.get("min_order_quantity", 1),
                "max_order_billing_cycle": arguments.get("max_order_billing_cycle", 0),
                "description": arguments.get("description", "")
            }
            result = await api._make_request("POST", "/admin/products", payload)
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "update_product":
            product_id = arguments.pop("product_id")
            payload = {k: v for k, v in arguments.items() if v is not None}
            result = await api._make_request("PUT", f"/admin/products/{product_id}", payload)
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "delete_product":
            product_id = arguments["product_id"]
            result = await api._make_request("DELETE", f"/admin/products/{product_id}")
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        # Category functions
        elif name == "list_categories":
            result = await api._make_request("GET", f"/admin/products_categories?brand_id={BRAND_ID}")
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "get_category":
            category_id = arguments["category_id"]
            result = await api._make_request("GET", f"/admin/products_categories/{category_id}")
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "create_category":
            payload = {
                "brand_id": BRAND_ID,
                "name": arguments["name"],
                "description": arguments.get("description", "")
            }
            result = await api._make_request("POST", "/admin/products_categories", payload)
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "update_category":
            category_id = arguments.pop("category_id")
            payload = {k: v for k, v in arguments.items() if v is not None}
            result = await api._make_request("PUT", f"/admin/products_categories/{category_id}", payload)
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "delete_category":
            category_id = arguments["category_id"]
            result = await api._make_request("DELETE", f"/admin/products_categories/{category_id}")
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        # Pricing functions
        elif name == "set_product_pricing":
            product_id = arguments["product_id"]
            pricelist_id = arguments.get("pricelist_id", "1")  # Default to main pricelist
            prices = arguments["prices"]
            
            payload = {"prices": prices}
            result = await api._make_request("PUT", f"/admin/pricelists/{pricelist_id}/{product_id}", payload)
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "get_product_pricing":
            product_id = arguments["product_id"]
            pricelist_id = arguments.get("pricelist_id", "1")  # Default to main pricelist
            result = await api._make_request("GET", f"/admin/pricelists/{pricelist_id}/{product_id}")
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        # Bundle management functions
        elif name == "add_products_to_bundle":
            bundle_id = arguments["bundle_id"]
            products = arguments["products"]
            payload = {"set_products": products}
            result = await api._make_request("POST", f"/admin/products/{bundle_id}/set_products", payload)
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "remove_product_from_bundle":
            bundle_id = arguments["bundle_id"]
            product_id = arguments["product_id"]
            result = await api._make_request("DELETE", f"/admin/products/{bundle_id}/set_products/{product_id}")
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        # Bundle functions
        elif name == "create_bundle":
            payload = {
                "brand_id": BRAND_ID,
                "name": arguments["name"],
                "category_id": arguments["category_id"],
                "product_type": 2,  # Bundle type
                "contract_type": arguments.get("contract_type", 0),
                "billing_cycle_months": arguments.get("billing_cycle_months", 12),
                "set_order_type": arguments.get("set_order_type", 0),
                "max_order_quantity": arguments.get("max_order_quantity", 0),
                "min_order_quantity": arguments.get("min_order_quantity", 1),
                "max_order_billing_cycle": arguments.get("max_order_billing_cycle", 0),
                "description": arguments.get("description", ""),
                "available_for_sales": not arguments.get("hide_catalog", True),
                "clients_can_order": not arguments.get("hide_catalog", True),
                "order_type": 1,
                "unit_quantity": 1,
                "set_price_type": 1
            }
            result = await api._make_request("POST", "/admin/products", payload)
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        # Generic API access
        elif name == "api_get":
            endpoint = arguments["endpoint"]
            # Add brand_id to query params if needed
            if "?" in endpoint:
                endpoint += f"&brand_id={BRAND_ID}"
            else:
                endpoint += f"?brand_id={BRAND_ID}"
            result = await api._make_request("GET", endpoint)
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "api_post":
            endpoint = arguments["endpoint"]
            data = arguments["data"]
            # Add brand_id if not present
            if "brand_id" not in data:
                data["brand_id"] = BRAND_ID
            result = await api._make_request("POST", endpoint, data)
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "api_put":
            endpoint = arguments["endpoint"]
            data = arguments["data"]
            result = await api._make_request("PUT", endpoint, data)
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        elif name == "api_delete":
            endpoint = arguments["endpoint"]
            result = await api._make_request("DELETE", endpoint)
            return [types.TextContent(type="text", text=json.dumps(result, indent=2))]
        
        else:
            raise ValueError(f"Unknown tool: {name}")
    
    except Exception as e:
        return [types.TextContent(type="text", text=f"Error: {str(e)}")]

async def main():
    # Run the server using stdin/stdout streams
    async with mcp.server.stdio.stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            InitializationOptions(
                server_name="upmind-api",
                server_version="1.0.0",
                capabilities=server.get_capabilities(
                    notification_options=NotificationOptions(),
                    experimental_capabilities={},
                ),
            ),
        )

if __name__ == "__main__":
    asyncio.run(main())