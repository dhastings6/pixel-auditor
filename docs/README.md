# Adobe Launch Data Element Analyzer

A powerful Node.js tool for analyzing Adobe Experience Platform Tags (formerly Adobe Launch) data element usage across properties. This tool uses the Adobe Reactor API to perform comprehensive analysis including direct usage detection, cross-reference analysis, and dependency tracking.

## 🚀 Features

- **Direct Usage Detection**: Finds data elements used in rules and extensions
- **Cross-Reference Analysis**: Identifies data elements used within other data elements
- **Multiple Reference Patterns**: Supports both `%dataElementName%` and `_satellite.getVar()` syntax
- **Comprehensive Reporting**: Detailed JSON output with usage locations and patterns
- **Dependency Tracking**: Resolves indirect usage through data element dependencies
- **API Integration**: Uses Adobe Reactor API for real-time data access

## 📊 Analysis Results

The tool provides accurate usage statistics by detecting:
- **Direct Usage**: Data elements referenced in rules and extensions
- **Indirect Usage**: Data elements referenced by other data elements
- **Cross-References**: Complete dependency mapping between data elements

### Example Results
```
📊 REACTOR API ANALYSIS RESULTS (WITH CROSS-REFERENCE ANALYSIS):

Total Data Elements: 970
Used in Rules: 577
Used in Extensions: 24
Used Indirectly (via other data elements): 150
Total Used: 751 (77%)
Unused: 222 (23%)
Cross-References Found: 256 data elements referenced by others
```

## 🛠️ Installation

1. Clone this repository:
```bash
git clone <repository-url>
cd adobe-launch-data-element-analyzer
```

2. Install dependencies:
```bash
npm install
```

3. Set up Adobe API credentials (see Configuration section)

## ⚙️ Configuration

### Adobe API Credentials

Create an `adobe-credentials.json` file in the root directory:

```json
{
  "API_KEY": "your_api_key_here",
  "ORG_ID": "your_org_id_here",
  "ACCESS_TOKEN": "your_access_token_here"
}
```

Or set environment variables:
```bash
export ADOBE_API_KEY="your_api_key_here"
export ADOBE_ORG_ID="your_org_id_here"
export ADOBE_ACCESS_TOKEN="your_access_token_here"
```

### Getting Adobe API Credentials

1. Go to [Adobe Developer Console](https://developer.adobe.com/console)
2. Create a new project or use existing one
3. Add the "Experience Platform Launch API" service
4. Generate OAuth Server-to-Server credentials
5. Copy the API Key, Organization ID, and generate an access token

## 🔧 Usage

### Complete Analysis
Analyze all data elements in the "Southwest .com and swabiz" property:
```bash
node reactorApiChecker.js --analyze
```

### Check Specific Data Element
Check usage of a specific data element:
```bash
node reactorApiChecker.js --check "data-element-name"
```

### Get Rule Details
Get detailed information about a specific rule:
```bash
node reactorApiChecker.js --rule RULE_ID
```

### List All Rules
List all rules in the property:
```bash
node reactorApiChecker.js --list-rules
```

### Help
View all available options:
```bash
node reactorApiChecker.js --help
```

## 📁 Output Files

The tool generates several output files:

- `reactor_api_analysis_results.json` - Complete analysis results with usage details
- `reactor_api_unused_data_elements.txt` - Simple list of unused data element names
- `rule_details_[RULE_ID].json` - Detailed rule information (when using --rule)
- `southwest_rules_list.json` - List of all rules (when using --list-rules)

## 🔍 Analysis Types

### 1. Direct Usage Detection
Finds data elements directly referenced in:
- Rule components (events, conditions, actions)
- Extension settings
- Custom code sections

### 2. Cross-Reference Analysis
Identifies data elements used within other data elements by analyzing:
- Data element source code
- JavaScript variable references
- Adobe Launch API calls

### 3. Dependency Resolution
Resolves indirect usage chains:
- Data Element A → Data Element B → Rule/Extension
- Multi-level dependency tracking
- Circular reference detection

## 🎯 Search Patterns

The tool searches for multiple reference patterns:

1. **Standard Syntax**: `%dataElementName%`
2. **JavaScript API (double quotes)**: `_satellite.getVar("dataElementName")`
3. **JavaScript API (single quotes)**: `_satellite.getVar('dataElementName')`

## 📈 Accuracy Improvements

This tool has undergone significant accuracy improvements:

| Version | Direct Usage | Indirect Usage | Total Used | Unused % |
|---------|-------------|----------------|------------|----------|
| Initial | 392 | 0 | 392 (40%) | 60% |
| Bug Fixed | 577 | 0 | 577 (59%) | 41% |
| Cross-Reference | 577 | 150 | 751 (77%) | 23% |

## 🚨 Important Notes

- **Read-Only**: This tool only reads data from Adobe Launch - it never modifies your configuration
- **API Limits**: Respects Adobe API rate limits with built-in delays
- **Property Specific**: Currently configured for "Southwest .com and swabiz" property
- **Credentials**: Keep your `adobe-credentials.json` file secure and never commit it to version control

## 🛡️ Security

- Add `adobe-credentials.json` to `.gitignore`
- Use environment variables in production
- Regularly rotate access tokens
- Follow Adobe's API security best practices

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

If you encounter issues:

1. Check your Adobe API credentials
2. Verify property access permissions
3. Review the console output for error messages
4. Check Adobe Developer Console for API status

## 🎉 Acknowledgments

- Built for Adobe Experience Platform Tags analysis
- Uses Adobe Reactor API for data access
- Inspired by the need for accurate data element usage tracking# adobe-launch-data-element-analyzer
