# Python Audit Tools Documentation

This document covers the Python-based audit tools for Adobe Launch properties, specialized for data layer analysis, pixel tracking compliance, and domain tracking verification.

## 📁 Python Tools Location

All Python audit scripts are located in the `scripts/` directory:

```
dataFinder/
├── scripts/
│   ├── data_a_audit.py            # Data layer audit
│   ├── pixel_rules_audit.py       # Pixel rules compliance audit
│   └── domain_tracking_audit.py   # Domain tracking audit
├── config/
│   ├── requirements.txt           # Python dependencies
│   └── adobe-api-credentials.json # API credentials
└── outputs/
    └── audit_results/             # Python audit outputs
        ├── data_a_search_results_*.json
        ├── pixel_rules_audit_*.json
        └── domain_tracking_audit_*.json
```

## 🚀 Setup & Installation

### Prerequisites
```bash
# Install Python dependencies
pip install -r config/requirements.txt
```

### Required Dependencies
- `requests` - HTTP requests for API calls
- `json` - JSON data processing
- `datetime` - Timestamp generation
- `os` - File system operations

## 📋 Available Audit Tools

### 1. **Data Layer Audit** (`data_a_audit.py`)

**Purpose**: Find and analyze `data_a` variable references across Adobe Launch properties.

**Usage**:
```bash
cd scripts
python data_a_audit.py
```

**What it audits**:
- ✅ **Data Elements**: Searches for data_a variable references
- ✅ **Rules**: Scans rule configurations for data_a usage  
- ✅ **Extensions**: Checks extension settings for data_a references
- ✅ **Custom Code**: Analyzes custom JavaScript code sections

**Output**: `outputs/audit_results/data_a_search_results_[PROPERTY_ID]_[TIMESTAMP].json`

### 2. **Pixel Rules Audit** (`pixel_rules_audit.py`)

**Purpose**: Audit pixel tracking rules for privacy compliance conditions.

**Usage**:
```bash
cd scripts  
python pixel_rules_audit.py
```

**What it audits**:
- 🎯 **Pixel Rules**: Finds all rules containing "pixel" in their names
- 🔒 **OneTrust Compliance**: Checks for `OnetrustActiveGroups` condition with `,C0004,` value
- 🍪 **Cookie Opt-Out**: Verifies "ID" cookie condition with "OPT_OUT" value
- 📊 **Compliance Reporting**: Shows which rules are missing required conditions

**Output**: `outputs/audit_results/pixel_rules_audit_[PROPERTY_ID]_[TIMESTAMP].json`

### 3. **Domain Tracking Audit** (`domain_tracking_audit.py`)

**Purpose**: Verify domain tracking configurations and cross-domain implementations.

**Usage**:
```bash
cd scripts
python domain_tracking_audit.py  
```

**What it audits**:
- 🌐 **Domain Configurations**: Checks domain tracking settings
- 🔗 **Cross-Domain Rules**: Verifies cross-domain tracking implementations
- 📡 **Tracking Pixels**: Analyzes domain-specific tracking configurations

**Output**: `outputs/audit_results/domain_tracking_audit_[PROPERTY_ID]_[TIMESTAMP].json`

## 📊 Audit Results & Reporting

### **Recent Compliance Results**:

**Pixel Rules Audit Summary**:
- ✅ **77 out of 86** pixel rules have both required conditions (89.5% compliance)
- ⚠️ **9 rules** need attention (mostly corporate-travel related)
- 📄 Detailed results saved with component-level analysis

### **Output File Structure**:
```json
{
  "audit_metadata": {
    "timestamp": "2025-01-XX_HHMMSS",
    "property_id": "PRe7dded73abf54750a52c54bc6fbb26e1",
    "property_name": "Southwest .com and swabiz",
    "total_rules_found": 86,
    "total_pixel_rules": 86
  },
  "compliance_summary": {
    "compliant_rules": 77,
    "non_compliant_rules": 9,
    "compliance_percentage": 89.5
  },
  "detailed_results": [...],
  "non_compliant_rules": [...]
}
```

## 🔧 Configuration

### **API Credentials**
The Python tools use the same credentials as the main analyzer:
```json
{
  "apiKey": "YOUR_API_KEY_HERE",
  "orgId": "YOUR_ORG_ID_HERE", 
  "accessToken": "YOUR_ACCESS_TOKEN_HERE"
}
```

### **Property Selection**
- Currently configured for "Southwest .com and swabiz" property
- Can be modified in the script files for different properties
- Future enhancement: Command-line property selection

### **Output Configuration**
- All results automatically saved to `outputs/audit_results/`
- Timestamped filenames for version tracking
- JSON format for programmatic processing
- Console output for immediate review

## 🚨 Important Notes

### **API Rate Limiting**
- Python tools include built-in delays between API calls
- Respects Adobe API rate limits
- Error handling for timeout and connection issues

### **Data Completeness**
- Analyzes all rule components (events, conditions, actions)
- Includes custom code sections and extension configurations
- Covers both published and draft rules

### **Security Considerations**
- Read-only operations - cannot modify Adobe Launch configurations
- API credentials stored locally in `config/` directory
- Never commit credentials to version control

## 🔮 Future Enhancements

1. **Command-Line Property Selection**: Interactive property choice
2. **Batch Processing**: Multiple properties simultaneously
3. **Custom Compliance Rules**: Configurable audit criteria
4. **Integration APIs**: Webhook support for automated auditing
5. **Visual Reports**: HTML/PDF report generation

## 🤝 Integration with Main Analyzer

The Python audit tools complement the main Node.js analyzer:

- **Node.js Tool**: Comprehensive data element usage analysis
- **Python Tools**: Specialized compliance and tracking audits
- **Shared Configuration**: Same API credentials and output structure
- **Combined Reporting**: Use both for complete Adobe Launch analysis

---

**Last Updated**: January 2025  
**Version**: 2.0 - Organized Structure with Enhanced Documentation