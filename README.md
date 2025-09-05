# Adobe Launch Data Element & Rule Analyzer

A comprehensive toolkit for analyzing Adobe Launch (Adobe Experience Platform Tags) implementations, including data element usage analysis, rule auditing, and pixel tracking verification.

## 🚀 Features

- **Comprehensive Data Element Analysis**: Find used/unused data elements across rules, extensions, and custom code
- **Property Selection**: Interactive property selection for multi-property organizations  
- **Custom Code Search**: Deep analysis of custom JavaScript code in rule components and extensions
- **Rule Analysis**: Detailed rule inspection and component analysis
- **Pixel Tracking Audits**: Python-based pixel and tracking verification
- **Cross-Reference Analysis**: Identify data element dependencies and relationships

## 📁 Project Structure

```
dataFinder/
├── scripts/                    # All executable scripts
│   ├── reactorApiChecker.js   # Main Node.js analyzer
│   ├── validateToken.js       # Adobe API token validator
│   ├── data_a_audit.py        # Python data layer audit
│   ├── domain_tracking_audit.py # Domain tracking audit
│   └── pixel_rules_audit.py   # Pixel rules audit
├── config/                     # Configuration files
│   ├── adobe-credentials.json # Adobe API credentials
│   ├── package.json           # Node.js dependencies
│   └── requirements.txt       # Python dependencies
├── outputs/                    # All analysis outputs
│   ├── analysis_results/      # Main analysis results
│   ├── audit_results/         # Python audit results
│   └── rule_details/          # Detailed rule information
├── docs/                       # Documentation
│   ├── README.md              # This file
│   ├── REACTOR_API_COMPARISON.md # API comparison docs
│   └── SAFETY_VERIFICATION.md # Safety guidelines
├── samples/                    # Sample data and examples
│   ├── dataElements.json      # Sample data elements
│   ├── rules.json             # Sample rules
│   └── *.json                 # Other sample files
└── temp/                       # Temporary files
```

## 🛠 Setup

### Prerequisites
- Node.js (v14+)
- Python 3.7+
- Adobe Developer Console access

### Installation

1. **Clone/Download the project**
2. **Install Node.js dependencies:**
   ```bash
   cd dataFinder
   npm install
   ```

3. **Install Python dependencies:**
   ```bash
   pip install -r config/requirements.txt
   ```

4. **Configure Adobe API credentials:**
   - Copy `config/adobe-credentials.json` and add your credentials:
   ```json
   {
     "apiKey": "YOUR_API_KEY_HERE",
     "orgId": "YOUR_ORG_ID_HERE", 
     "accessToken": "YOUR_ACCESS_TOKEN_HERE"
   }
   ```

## 📋 Usage

### Main Reactor API Analyzer

The primary tool for comprehensive Adobe Launch analysis:

```bash
# Show all available options
node scripts/reactorApiChecker.js --help

# List all properties in your organization
node scripts/reactorApiChecker.js --list-properties

# Perform comprehensive analysis (with interactive property selection)
node scripts/reactorApiChecker.js --analyze

# Analyze a specific property
node scripts/reactorApiChecker.js --analyze --property "Southwest .com and swabiz"

# Check specific data element usage
node scripts/reactorApiChecker.js --check "hostname" --property "SWA Getaways UI"

# Quick test of a data element (sample of rules)
node scripts/reactorApiChecker.js --quick-test "search.packagetype" --property "SWA Getaways UI"

# List all rules in a property
node scripts/reactorApiChecker.js --list-rules --property "Southwest .com and swabiz"

# Get detailed information about a specific rule
node scripts/reactorApiChecker.js --rule "RLd02d80e6f5844f19a0d3a3cb15996e2a"
```

### Python Audit Scripts

Specialized auditing tools for pixel tracking and data layer analysis:

```bash
# Run data layer audit
cd scripts && python data_a_audit.py

# Run pixel rules audit  
cd scripts && python pixel_rules_audit.py

# Run domain tracking audit
cd scripts && python domain_tracking_audit.py
```

## 📊 Output Files

### Analysis Results (`outputs/analysis_results/`)
- `reactor_api_analysis_results.json` - Complete analysis with usage details
- `reactor_api_unused_data_elements.txt` - List of unused data elements
- `southwest_*.json` - Property-specific analysis results
- `southwest_*.md` - Analysis summaries and reports

### Rule Details (`outputs/rule_details/`)
- `rule_details_[RULE_ID].json` - Detailed rule component information

### Audit Results (`outputs/audit_results/`)
- `pixel_rules_audit_*.json` - Pixel tracking audit results
- `data_a_search_results_*.json` - Data layer search results
- `domain_tracking_audit_*.json` - Domain tracking results

## 🔍 Key Features Explained

### Comprehensive Search Logic
The analyzer searches for data element usage in:
- **Rule Components**: Standard settings and custom JavaScript code
- **Extensions**: Configuration settings and custom code sections
- **Cross-References**: Data elements that reference other data elements

### Search Patterns
- `%dataElementName%` - Standard Launch syntax
- `_satellite.getVar("dataElementName")` - JavaScript API calls
- Custom code sections: `customSetup.source`, `source`, `code` fields

### Property Selection
- Interactive selection from all available properties
- Direct property specification via `--property` flag
- Automatic property discovery and listing

## 🚨 Important Notes

### Data Element Usage Detection
The analyzer now correctly identifies data elements used in:
- ✅ Rule component custom JavaScript code
- ✅ Extension custom code sections (e.g., Adobe Analytics custom setup)
- ✅ Cross-references between data elements
- ✅ All standard Launch configuration fields

### API Rate Limiting
- The tool includes built-in delays to respect Adobe API limits
- Large properties may take several minutes to analyze completely
- Use `--quick-test` for faster validation of specific elements

### Credentials Security
- Never commit `adobe-credentials.json` to version control
- Access tokens expire every 24 hours and need refreshing
- Use environment variables for CI/CD environments

## 🤝 Contributing

1. Follow the established project structure
2. Place scripts in `scripts/`
3. Put outputs in appropriate `outputs/` subdirectories  
4. Update documentation for new features
5. Test with multiple properties before committing

## 📚 Additional Documentation

- `docs/REACTOR_API_COMPARISON.md` - API comparison and methodology
- `docs/SAFETY_VERIFICATION.md` - Safety guidelines and best practices
- `docs/python_audit_readme.md` - Python audit tools documentation

---

**Last Updated**: January 2025
**Version**: 2.0 - Organized Structure with Enhanced Search Logic
