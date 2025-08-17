# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2024-12-17

### Added
- Initial release of Upmind MCP Server
- Product management tools (create, read, update, delete)
- Category management tools (create, read, update, delete)
- Pricing management tools (set and get product pricing)
- Bundle creation and management tools
- Generic API access tools (GET, POST, PUT, DELETE)
- Environment variable configuration for secure credential management
- Comprehensive error handling and validation
- Full MCP protocol compliance

### Features
- **Product Tools**: `list_products`, `get_product`, `create_product`, `update_product`, `delete_product`
- **Category Tools**: `list_categories`, `get_category`, `create_category`, `update_category`, `delete_category`
- **Pricing Tools**: `set_product_pricing`, `get_product_pricing`
- **Bundle Tools**: `create_bundle`, `add_products_to_bundle`, `remove_product_from_bundle`
- **Generic API Tools**: `api_get`, `api_post`, `api_put`, `api_delete`

### Security
- Credentials stored in environment variables only
- No hardcoded API keys or sensitive data in source code
- Secure JWT token authentication with Upmind API

### Documentation
- Complete README with setup instructions
- Example configuration file
- API usage examples
- MIT license
- Python packaging configuration