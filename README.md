# Pixel Auditor

A comprehensive Adobe Launch auditing toolkit for tracking pixel compliance, data element analysis, and domain tracking across Adobe Launch properties.

## 🎯 Overview

Pixel Auditor is a powerful Python-based toolkit designed to audit Adobe Launch properties for:
- **Tracking Pixel Compliance**: Ensures tracking pixels have proper privacy conditions
- **Data Element Analysis**: Identifies unused or problematic data elements
- **Domain Tracking**: Detects tracking domains across rules, data elements, and extensions
- **Privacy Compliance**: Validates OnetrustActiveGroups and Cookie conditions

## 🚀 Features

### 1. Pixel Rules Audit (`pixel_rules_audit.py`)
- **Domain-based Detection**: Scans 134+ known tracking domains
- **Privacy Compliance**: Checks for required privacy conditions:
  - OnetrustActiveGroups condition with value `,C0004,`
  - Cookie condition for 'ID' with value 'OPT_OUT'
- **Comprehensive Reporting**: Detailed compliance reports with rule-by-rule analysis

### 2. Data Element Audit (`data_a_audit.py`)
- **Usage Analysis**: Identifies unused data elements across properties
- **Reference Tracking**: Finds all references to specific data elements
- **Custom Setup Analysis**: Line-by-line JavaScript code analysis
- **Southwest Airlines Focus**: Specialized analysis for Southwest properties

### 3. Domain Tracking Audit (`domain_tracking_audit.py`)
- **Multi-Component Scanning**: Analyzes rules, data elements, and extensions
- **Tracking Domain Detection**: Identifies 134+ advertising and tracking domains
- **Comprehensive Coverage**: Social media, analytics, DSPs, SSPs, and more

## 📋 Prerequisites

- Python 3.7+
- Adobe Launch API credentials
- Required Python packages (see `config/requirements.txt`)

## 🛠️ Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/[your-username]/pixel-auditor.git
   cd pixel-auditor
   ```

2. **Install dependencies**:
   ```bash
   pip install -r config/requirements.txt
   ```

3. **Configure credentials**:
   - Copy `config/adobe-credentials.template.json` to `config/adobe-api-credentials.json`
   - Fill in your Adobe Launch API credentials:
     ```json
     {
       "accessToken": "your_access_token",
       "apiKey": "your_api_key",
       "companyId": "your_company_id"
     }
     ```

## 🎮 Usage

### Pixel Rules Audit
```bash
python scripts/pixel_rules_audit.py
```
- Select a property from the list
- Review compliance results
- Check detailed reports in `outputs/audit_results/`

### Data Element Audit
```bash
python scripts/data_a_audit.py
```
- Choose between specific property or comprehensive audit
- Analyze data element usage patterns
- Review unused elements and references

### Domain Tracking Audit
```bash
python scripts/domain_tracking_audit.py
```
- Select property for domain analysis
- Review tracking domain detection results
- Check compliance across all components

## 📊 Output Files

All audit results are saved to `outputs/audit_results/` with timestamps:
- `pixel_rules_audit_[property_id]_[timestamp].json`
- `data_a_search_results_[property_id]_[timestamp].json`
- `domain_tracking_audit_[property_id]_[timestamp].json`

## 🔍 Tracking Domains Detected

The toolkit detects 134+ tracking domains including:

### Social Media Tracking
- Facebook, LinkedIn, Pinterest, Snapchat, TikTok, Reddit, Quora

### Google Ecosystem
- Google Tag Manager, Google Analytics, DoubleClick, Google Ad Services

### Advertising Platforms
- Microsoft/Bing, Amazon Advertising, various DSPs and SSPs

### Analytics & Customer Data
- Segment, Mixpanel, Heap Analytics, Tealium

### A/B Testing & Optimization
- Optimizely, Visual Website Optimizer

### User Experience & Heatmaps
- Hotjar, FullStory, Mouseflow, Crazy Egg, Contentsquare

### Marketing Automation
- HubSpot, Marketo, Pardot, Klaviyo, Customer.io, Iterable

### Affiliate Marketing
- Impact, Rakuten, CJ Affiliate, ShareASale, Awin, Partnerize

## 📁 Project Structure

```
pixel-auditor/
├── config/
│   ├── adobe-api-credentials.json      # API credentials
│   ├── adobe-credentials.template.json  # Template for credentials
│   └── requirements.txt                # Python dependencies
├── docs/
│   ├── README.md                       # This file
│   ├── DOCUMENTATION_INDEX.md          # Documentation index
│   ├── python_audit_readme.md         # Python audit documentation
│   ├── REACTOR_API_COMPARISON.md      # API comparison docs
│   └── SAFETY_VERIFICATION.md         # Safety verification docs
├── outputs/
│   ├── analysis_results/              # Analysis output files
│   └── audit_results/                 # Audit result files
├── samples/                           # Sample data files
├── scripts/
│   ├── data_a_audit.py               # Data element audit script
│   ├── domain_tracking_audit.py     # Domain tracking audit script
│   ├── pixel_rules_audit.py         # Pixel rules audit script
│   ├── reactorApiChecker.js         # JavaScript API checker
│   └── validateToken.js             # Token validation script
└── temp/                            # Temporary files
```

## 🔧 Configuration

### Adobe Launch API Setup
1. Obtain API credentials from Adobe Launch
2. Configure `config/adobe-api-credentials.json` with:
   - `accessToken`: Your Adobe Launch API access token
   - `apiKey`: Your Adobe Launch API key
   - `companyId`: Your Adobe Launch company ID

### Customization
- Modify `TRACKING_DOMAINS` list in scripts to add/remove domains
- Adjust privacy condition values as needed
- Customize output formats and reporting

## 📈 Sample Output

### Pixel Rules Audit Results
```
🚨 TRACKING RULES COMPLIANCE AUDIT RESULTS:
   Property: Southwest .com and swabiz
   Detection method: Domain-based
   Total rules scanned: 549
   Rules with tracking domains found: 78
   Unique tracking domains detected: 13
   Rules with OnetrustActiveGroups condition: 66
   Rules with Cookie OPT_OUT condition: 76
   Rules with BOTH conditions (compliant): 66
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🆘 Support

For support and questions:
- Create an issue in the GitHub repository
- Check the documentation in the `docs/` folder
- Review sample outputs in `outputs/audit_results/`

## 🔄 Version History

- **v1.0.0**: Initial release with pixel rules audit
- **v1.1.0**: Added domain tracking audit
- **v1.2.0**: Enhanced data element analysis
- **v1.3.0**: Fixed path issues and improved reporting

---

**Pixel Auditor** - Ensuring Adobe Launch compliance and optimization across your digital properties.