// Reactor API Data Element Checker
// Uses Adobe Experience Platform Tags API for comprehensive analysis
const https = require('https');
const fs = require('fs');

class ReactorApiChecker {
    constructor() {
        this.apiKey = null;
        this.orgId = null;
        this.accessToken = null;
        this.baseUrl = 'https://reactor.adobe.io/';
        
        // Load credentials from environment or config file
        this.loadCredentials();
    }
    
    /**
     * Load API credentials from environment variables or config file
     */
    loadCredentials() {
        // Try to load from environment variables first
        this.apiKey = process.env.ADOBE_API_KEY;
        this.orgId = process.env.ADOBE_ORG_ID;
        this.accessToken = process.env.ADOBE_ACCESS_TOKEN;
        
        // Try to load from config file if env vars not found
        if (!this.apiKey || !this.orgId || !this.accessToken) {
            try {
                const config = JSON.parse(fs.readFileSync('../config/adobe-credentials.json', 'utf8'));
                this.apiKey = this.apiKey || config.apiKey;
                this.orgId = this.orgId || config.orgId;
                this.accessToken = this.accessToken || config.accessToken;
            } catch (error) {
                console.log('⚠️  No credentials found in environment or config/adobe-credentials.json');
            }
        }
    }
    
    /**
     * Make authenticated request to Reactor API
     */
    async makeApiRequest(endpoint) {
        return new Promise((resolve, reject) => {
            if (!this.apiKey || !this.orgId || !this.accessToken) {
                reject(new Error('Missing Adobe API credentials. Please set environment variables or create config/adobe-credentials.json'));
                return;
            }
            
            const options = {
                hostname: 'reactor.adobe.io',
                path: endpoint,
                method: 'GET',
                headers: {
                    'Authorization': `Bearer ${this.accessToken}`,
                    'x-api-key': this.apiKey,
                    'x-gw-ims-org-id': this.orgId,
                    'Accept': 'application/vnd.api+json;revision=1',
                    'Content-Type': 'application/vnd.api+json'
                }
            };
            
            const req = https.request(options, (res) => {
                let data = '';
                
                res.on('data', (chunk) => {
                    data += chunk;
                });
                
                res.on('end', () => {
                    if (res.statusCode === 200) {
                        try {
                            resolve(JSON.parse(data));
                        } catch (error) {
                            reject(new Error(`Failed to parse JSON response: ${error.message}`));
                        }
                    } else {
                        reject(new Error(`API request failed with status ${res.statusCode}: ${data}`));
                    }
                });
            });
            
            req.on('error', (error) => {
                reject(error);
            });
            
            req.setTimeout(30000, () => {
                req.abort();
                reject(new Error('Request timeout'));
            });
            
            req.end();
        });
    }
    
    /**
     * Get all companies for the organization
     */
    async getCompanies() {
        console.log('🏢 Fetching companies...');
        const response = await this.makeApiRequest('/companies');
        return response.data;
    }
    
    /**
     * Get all properties for a company
     */
    async getProperties(companyId) {
        console.log(`📋 Fetching properties for company ${companyId}...`);
        const response = await this.makeApiRequest(`/companies/${companyId}/properties`);
        return response.data;
    }
    
    /**
     * Get all data elements for a property (with pagination)
     */
    async getDataElements(propertyId) {
        console.log(`📊 Fetching data elements for property ${propertyId}...`);
        
        let allDataElements = [];
        let nextPageUrl = `/properties/${propertyId}/data_elements?page[size]=100`;
        
        while (nextPageUrl) {
            const response = await this.makeApiRequest(nextPageUrl);
            
            if (response.data) {
                allDataElements.push(...response.data);
                console.log(`   Retrieved ${response.data.length} data elements (total: ${allDataElements.length})`);
            }
            
            // Check for next page
            nextPageUrl = response.links?.next ? response.links.next.replace('https://reactor.adobe.io', '') : null;
            
            if (nextPageUrl) {
                console.log(`   Fetching next page...`);
                // Small delay to be respectful to API
                await new Promise(resolve => setTimeout(resolve, 200));
            }
        }
        
        console.log(`✅ Total data elements retrieved: ${allDataElements.length}`);
        return allDataElements;
    }
    
    /**
     * Get a single rule by ID
     */
    async getRule(ruleId) {
        console.log(`📜 Fetching rule ${ruleId}...`);
        const response = await this.makeApiRequest(`/rules/${ruleId}`);
        return response.data;
    }

    /**
     * Get all rules for a property (with pagination)
     */
    async getRules(propertyId) {
        console.log(`📜 Fetching rules for property ${propertyId}...`);
        
        let allRules = [];
        let nextPageUrl = `/properties/${propertyId}/rules?page[size]=100`;
        
        while (nextPageUrl) {
            const response = await this.makeApiRequest(nextPageUrl);
            
            if (response.data) {
                allRules.push(...response.data);
                console.log(`   Retrieved ${response.data.length} rules (total: ${allRules.length})`);
            }
            
            // Check for next page
            nextPageUrl = response.links?.next ? response.links.next.replace('https://reactor.adobe.io', '') : null;
            
            if (nextPageUrl) {
                console.log(`   Fetching next page...`);
                await new Promise(resolve => setTimeout(resolve, 200));
            }
        }
        
        console.log(`✅ Total rules retrieved: ${allRules.length}`);
        return allRules;
    }
    
    /**
     * Get all rule components (events, conditions, actions) for a rule
     */
    async getRuleComponents(ruleId) {
        // Reduced logging to avoid overwhelming output
        const response = await this.makeApiRequest(`/rules/${ruleId}/rule_components`);
        
        if (!response) {
            console.log(`   ⚠️  No response for rule ${ruleId}`);
            return [];
        }
        
        if (!response.data) {
            console.log(`   ⚠️  No data in response for rule ${ruleId}`);
            return [];
        }
        
        return response.data;
    }
    
    /**
     * Get all extensions for a property
     */
    async getExtensions(propertyId) {
        console.log(`🔌 Fetching extensions for property ${propertyId}...`);
        const response = await this.makeApiRequest(`/properties/${propertyId}/extensions`);
        return response.data;
    }
    
    /**
     * Check if a data element is referenced in rule components
     */
    checkDataElementInRuleComponents(dataElementName, ruleComponents) {
        const searchPatterns = [
            `%${dataElementName}%`,  // Standard data element reference syntax
            `_satellite.getVar("${dataElementName}")`,  // JavaScript API syntax
            `_satellite.getVar('${dataElementName}')`   // JavaScript API syntax with single quotes
        ];
        const foundIn = [];
        
        ruleComponents.forEach(component => {
            try {
                // Ensure component has the expected structure
                if (!component || !component.attributes) {
                    return;
                }
                
                const settings = component.attributes.settings;
                if (!settings) {
                    return;
                }
                
                // Convert settings to string for initial search
                const componentStr = JSON.stringify(settings);
                let matchedPattern = searchPatterns.find(pattern => componentStr.includes(pattern));
                let foundLocation = 'settings';
                
                // If not found in the basic settings, try to parse and check customSetup
                if (!matchedPattern) {
                    try {
                        const parsedSettings = typeof settings === 'string' ? JSON.parse(settings) : settings;
                        
                        // Check in customSetup.source if it exists
                        if (parsedSettings.customSetup && parsedSettings.customSetup.source) {
                            const customCode = parsedSettings.customSetup.source;
                            matchedPattern = searchPatterns.find(pattern => customCode.includes(pattern));
                            if (matchedPattern) {
                                foundLocation = 'customSetup.source';
                            }
                        }
                        
                        // Also check other potential locations in parsed settings
                        if (!matchedPattern) {
                            const parsedStr = JSON.stringify(parsedSettings);
                            matchedPattern = searchPatterns.find(pattern => parsedStr.includes(pattern));
                            if (matchedPattern) {
                                foundLocation = 'parsed_settings';
                            }
                        }
                    } catch (parseError) {
                        // If parsing fails, we already checked the raw string above
                    }
                }
                
                // If found, add to results
                if (matchedPattern) {
                    foundIn.push({
                        componentId: component.id,
                        componentType: component.attributes.delegate_descriptor_id,
                        ruleId: component.relationships?.rule?.data?.id || 'unknown',
                        matchedPattern: matchedPattern,
                        foundLocation: foundLocation,
                        settings: settings
                    });
                }
            } catch (error) {
                console.log(`   ⚠️  Error checking component: ${error.message}`);
            }
        });
        
        return foundIn;
    }
    
    /**
     * Check if a data element is referenced in extensions
     */
    checkDataElementInExtensions(dataElementName, extensions) {
        const searchPatterns = [
            `%${dataElementName}%`,  // Standard data element reference syntax
            `_satellite.getVar("${dataElementName}")`,  // JavaScript API syntax
            `_satellite.getVar('${dataElementName}')`   // JavaScript API syntax with single quotes
        ];
        const foundIn = [];
        
        extensions.forEach(extension => {
            try {
                const settings = extension.attributes.settings;
                if (!settings) {
                    return;
                }
                
                // Convert settings to string for initial search
                const extensionStr = JSON.stringify(settings);
                let matchedPattern = searchPatterns.find(pattern => extensionStr.includes(pattern));
                let foundLocation = 'settings';
                
                // If not found in the basic settings, try to parse and check custom code sections
                if (!matchedPattern) {
                    try {
                        const parsedSettings = typeof settings === 'string' ? JSON.parse(settings) : settings;
                        
                        // Check in customSetup.source if it exists (similar to rule components)
                        if (parsedSettings.customSetup && parsedSettings.customSetup.source) {
                            const customCode = parsedSettings.customSetup.source;
                            matchedPattern = searchPatterns.find(pattern => customCode.includes(pattern));
                            if (matchedPattern) {
                                foundLocation = 'customSetup.source';
                            }
                        }
                        
                        // Check for other common custom code locations in extensions
                        if (!matchedPattern) {
                            // Check for 'source' field directly (common in custom code extensions)
                            if (parsedSettings.source) {
                                const sourceCode = parsedSettings.source;
                                matchedPattern = searchPatterns.find(pattern => sourceCode.includes(pattern));
                                if (matchedPattern) {
                                    foundLocation = 'source';
                                }
                            }
                        }
                        
                        // Check for 'code' field (another common location)
                        if (!matchedPattern && parsedSettings.code) {
                            const codeContent = parsedSettings.code;
                            matchedPattern = searchPatterns.find(pattern => codeContent.includes(pattern));
                            if (matchedPattern) {
                                foundLocation = 'code';
                            }
                        }
                        
                        // Also check other potential locations in parsed settings
                        if (!matchedPattern) {
                            const parsedStr = JSON.stringify(parsedSettings);
                            matchedPattern = searchPatterns.find(pattern => parsedStr.includes(pattern));
                            if (matchedPattern) {
                                foundLocation = 'parsed_settings';
                            }
                        }
                    } catch (parseError) {
                        // If parsing fails, we already checked the raw string above
                    }
                }
                
                // If found, add to results
                if (matchedPattern) {
                    foundIn.push({
                        extensionId: extension.id,
                        extensionName: extension.attributes.display_name,
                        matchedPattern: matchedPattern,
                        foundLocation: foundLocation,
                        settings: extension.attributes.settings
                    });
                }
            } catch (error) {
                console.log(`   ⚠️  Error checking extension ${extension.id}: ${error.message}`);
            }
        });
        
        return foundIn;
    }
    
    /**
     * Check if data elements reference other data elements (cross-reference analysis)
     */
    checkDataElementCrossReferences(dataElements) {
        const crossReferences = new Map(); // dataElementName -> Set of data elements that reference it
        const referencedBy = new Map(); // dataElementName -> Set of data elements it references
        
        console.log('🔗 Analyzing data element cross-references...');
        
        dataElements.forEach(dataElement => {
            const dataElementName = dataElement.attributes.name;
            const settings = dataElement.attributes.settings;
            
            if (!settings) return;
            
            try {
                // Parse settings to get the source code
                let sourceCode = '';
                if (typeof settings === 'string') {
                    const parsedSettings = JSON.parse(settings);
                    sourceCode = parsedSettings.source || parsedSettings.path || '';
                    
                    // Also check customSetup.source for custom code
                    if (!sourceCode && parsedSettings.customSetup && parsedSettings.customSetup.source) {
                        sourceCode = parsedSettings.customSetup.source;
                    }
                } else if (typeof settings === 'object') {
                    sourceCode = settings.source || settings.path || '';
                    
                    // Also check customSetup.source for custom code
                    if (!sourceCode && settings.customSetup && settings.customSetup.source) {
                        sourceCode = settings.customSetup.source;
                    }
                }
                
                if (!sourceCode) return;
                
                // Find all data element references in this data element's source code
                const referencedDataElements = new Set();
                
                // Search for all other data elements in this source code
                dataElements.forEach(otherDataElement => {
                    const otherName = otherDataElement.attributes.name;
                    if (otherName === dataElementName) return; // Don't self-reference
                    
                    const searchPatterns = [
                        `%${otherName}%`,  // Standard data element reference syntax
                        `_satellite.getVar("${otherName}")`,  // JavaScript API syntax
                        `_satellite.getVar('${otherName}')`   // JavaScript API syntax with single quotes
                    ];
                    
                    const isReferenced = searchPatterns.some(pattern => sourceCode.includes(pattern));
                    if (isReferenced) {
                        referencedDataElements.add(otherName);
                        
                        // Track cross-references
                        if (!crossReferences.has(otherName)) {
                            crossReferences.set(otherName, new Set());
                        }
                        crossReferences.get(otherName).add(dataElementName);
                    }
                });
                
                if (referencedDataElements.size > 0) {
                    referencedBy.set(dataElementName, referencedDataElements);
                }
                
            } catch (error) {
                console.log(`   ⚠️  Error parsing data element ${dataElementName}: ${error.message}`);
            }
        });
        
        console.log(`✅ Found ${crossReferences.size} data elements referenced by other data elements`);
        console.log(`✅ Found ${referencedBy.size} data elements that reference others\n`);
        
        return { crossReferences, referencedBy };
    }
    
    /**
     * Resolve indirect usage through data element dependencies
     */
    resolveIndirectUsage(directlyUsed, referencedBy) {
        const indirectlyUsed = new Set();
        const toProcess = new Set(directlyUsed);
        const processed = new Set();
        
        console.log('🔍 Resolving indirect data element usage...');
        
        while (toProcess.size > 0) {
            const current = toProcess.values().next().value;
            toProcess.delete(current);
            processed.add(current);
            
            // Find all data elements that this one references (dependencies)
            if (referencedBy.has(current)) {
                referencedBy.get(current).forEach(referencedElement => {
                    if (!processed.has(referencedElement) && !directlyUsed.has(referencedElement)) {
                        indirectlyUsed.add(referencedElement);
                        toProcess.add(referencedElement);
                    }
                });
            }
        }
        
        console.log(`✅ Found ${indirectlyUsed.size} indirectly used data elements\n`);
        return indirectlyUsed;
    }
    
    /**
     * Select a property interactively from available properties
     */
    async selectProperty(properties) {
        const readline = require('readline');
        const rl = readline.createInterface({
            input: process.stdin,
            output: process.stdout
        });

        return new Promise((resolve) => {
            console.log(`📋 Available properties:`);
            properties.forEach((p, index) => {
                console.log(`   ${index + 1}. ${p.attributes.name} (${p.id})`);
            });
            console.log(`   0. Exit\n`);

            rl.question('Select a property by number: ', (answer) => {
                const selection = parseInt(answer);
                rl.close();

                if (selection === 0) {
                    console.log('👋 Exiting...');
                    resolve(null);
                } else if (selection >= 1 && selection <= properties.length) {
                    const selectedProperty = properties[selection - 1];
                    console.log(`✅ Selected: ${selectedProperty.attributes.name}\n`);
                    resolve(selectedProperty);
                } else {
                    console.log('❌ Invalid selection. Please try again.');
                    resolve(null);
                }
            });
        });
    }

    /**
     * Comprehensive analysis using Reactor API
     */
    async performComprehensiveAnalysis(propertyName = null) {
        try {
            console.log('🚀 STARTING REACTOR API COMPREHENSIVE ANALYSIS\n');
            
            // Get all companies first
            const companies = await this.getCompanies();
            console.log(`✅ Found ${companies.length} companies\n`);
            
            if (companies.length === 0) {
                console.log('❌ No companies found. Please check your credentials and permissions.');
                return;
            }
            
            // Get properties for the first company
            const company = companies[0];
            console.log(`🏢 Company: ${company.attributes.name} (${company.id})`);
            
            const properties = await this.getProperties(company.id);
            console.log(`✅ Found ${properties.length} properties\n`);
            
            if (properties.length === 0) {
                console.log('❌ No properties found for this company.');
                return;
            }
            
            let property;
            
            if (propertyName) {
                // Find the specific property by name
                property = properties.find(p => p.attributes.name === propertyName);
                if (!property) {
                    console.log(`❌ Property "${propertyName}" not found.`);
                    console.log(`📋 Available properties:`);
                    properties.forEach((p, index) => {
                        console.log(`   ${index + 1}. ${p.attributes.name} (${p.id})`);
                    });
                    return;
                }
            } else {
                // Let user select from available properties
                property = await this.selectProperty(properties);
                if (!property) {
                    return;
                }
            }
            
            console.log(`📋 Analyzing property: ${property.attributes.name} (${property.id})\n`);
            
            // Get all data for the property
            const [dataElements, rules, extensions] = await Promise.all([
                this.getDataElements(property.id),
                this.getRules(property.id),
                this.getExtensions(property.id)
            ]);
            
            // Ensure we have valid arrays
            const validDataElements = dataElements || [];
            const validRules = rules || [];
            const validExtensions = extensions || [];
            
            console.log(`📊 Retrieved:`);
            console.log(`   Data Elements: ${validDataElements.length}`);
            console.log(`   Rules: ${validRules.length}`);
            console.log(`   Extensions: ${validExtensions.length}\n`);
            
            // Get all rule components for all rules
            console.log('🔧 Fetching rule components...');
            const allRuleComponents = [];
            for (const rule of validRules) {
                try {
                    const components = await this.getRuleComponents(rule.id);
                    if (components && Array.isArray(components)) {
                        allRuleComponents.push(...components);
                    }
                    // Small delay to be respectful to API
                    await new Promise(resolve => setTimeout(resolve, 100));
                } catch (error) {
                    console.log(`   ⚠️  Failed to fetch components for rule ${rule.id}: ${error.message}`);
                }
            }
            
            console.log(`✅ Retrieved ${allRuleComponents.length} rule components\n`);
            
            // Analyze data element cross-references first
            const { crossReferences, referencedBy } = this.checkDataElementCrossReferences(validDataElements);
            
            // Analyze direct usage in rules and extensions
            console.log('🔍 Analyzing direct data element usage...\n');
            const directUsage = {
                usedInRules: new Set(),
                usedInExtensions: new Set(),
                ruleUsageDetails: new Map(),
                extensionUsageDetails: new Map()
            };
            
            for (const dataElement of validDataElements) {
                const dataElementName = dataElement.attributes.name;
                
                // Progress indicator
                if ((validDataElements.indexOf(dataElement) + 1) % 100 === 0) {
                    console.log(`   Progress: ${validDataElements.indexOf(dataElement) + 1}/${validDataElements.length} data elements checked`);
                }
                
                // Check in rule components
                const ruleUsage = this.checkDataElementInRuleComponents(dataElementName, allRuleComponents);
                
                // Check in extensions
                const extensionUsage = this.checkDataElementInExtensions(dataElementName, validExtensions);
                
                if (ruleUsage.length > 0) {
                    directUsage.usedInRules.add(dataElementName);
                    directUsage.ruleUsageDetails.set(dataElementName, {
                        name: dataElementName,
                        id: dataElement.id,
                        type: dataElement.attributes.delegate_descriptor_id,
                        settings: dataElement.attributes.settings,
                        usage: ruleUsage
                    });
                }
                
                if (extensionUsage.length > 0) {
                    directUsage.usedInExtensions.add(dataElementName);
                    directUsage.extensionUsageDetails.set(dataElementName, {
                        name: dataElementName,
                        id: dataElement.id,
                        type: dataElement.attributes.delegate_descriptor_id,
                        settings: dataElement.attributes.settings,
                        usage: extensionUsage
                    });
                }
            }
            
            // Resolve indirect usage through cross-references
            const allDirectlyUsed = new Set([...directUsage.usedInRules, ...directUsage.usedInExtensions]);
            const indirectlyUsed = this.resolveIndirectUsage(allDirectlyUsed, referencedBy);
            
            // Build final results with cross-reference analysis
            const results = {
                total: validDataElements.length,
                usedInRules: Array.from(directUsage.ruleUsageDetails.values()),
                usedInExtensions: Array.from(directUsage.extensionUsageDetails.values()),
                usedIndirectly: [],
                unused: [],
                crossReferences: {
                    totalCrossReferences: crossReferences.size,
                    referencedBy: Object.fromEntries(
                        Array.from(referencedBy.entries()).map(([key, value]) => [key, Array.from(value)])
                    )
                }
            };
            
            // Add indirectly used data elements
            for (const dataElementName of indirectlyUsed) {
                const dataElement = validDataElements.find(de => de.attributes.name === dataElementName);
                if (dataElement) {
                    results.usedIndirectly.push({
                        name: dataElementName,
                        id: dataElement.id,
                        type: dataElement.attributes.delegate_descriptor_id,
                        settings: dataElement.attributes.settings,
                        referencedBy: Array.from(crossReferences.get(dataElementName) || [])
                    });
                }
            }
            
            // Add truly unused data elements (not used directly or indirectly)
            const allUsed = new Set([...allDirectlyUsed, ...indirectlyUsed]);
            for (const dataElement of validDataElements) {
                const dataElementName = dataElement.attributes.name;
                if (!allUsed.has(dataElementName)) {
                    results.unused.push({
                        name: dataElementName,
                        id: dataElement.id,
                        type: dataElement.attributes.delegate_descriptor_id,
                        settings: dataElement.attributes.settings
                    });
                }
            }
            
            // Generate summary
            console.log('📊 REACTOR API ANALYSIS RESULTS (WITH CROSS-REFERENCE ANALYSIS):\n');
            console.log(`Total Data Elements: ${results.total}`);
            console.log(`Used in Rules: ${results.usedInRules.length}`);
            console.log(`Used in Extensions: ${results.usedInExtensions.length}`);
            console.log(`Used Indirectly (via other data elements): ${results.usedIndirectly.length}`);
            const totalUsed = results.usedInRules.length + results.usedInExtensions.length + results.usedIndirectly.length;
            console.log(`Total Used: ${totalUsed} (${Math.round((totalUsed / results.total) * 100)}%)`);
            console.log(`Unused: ${results.unused.length} (${Math.round((results.unused.length / results.total) * 100)}%)`);
            console.log(`Cross-References Found: ${results.crossReferences.totalCrossReferences} data elements referenced by others\n`);
            
            // Save detailed results
            fs.writeFileSync('../outputs/analysis_results/reactor_api_analysis_results.json', JSON.stringify(results, null, 2));
            
            // Save unused list
            const unusedNames = results.unused.map(item => item.name);
            fs.writeFileSync('../outputs/analysis_results/reactor_api_unused_data_elements.txt', unusedNames.join('\n'));
            
            console.log('✅ Results saved:');
            console.log('   📄 outputs/analysis_results/reactor_api_analysis_results.json - Detailed analysis');
            console.log('   📄 outputs/analysis_results/reactor_api_unused_data_elements.txt - Unused data elements list');
            
            return results;
            
        } catch (error) {
            console.error('❌ Analysis failed:', error.message);
            
            if (error.message.includes('credentials')) {
                console.log('\n💡 To set up credentials:');
                console.log('1. Create config/adobe-credentials.json with your API credentials');
                console.log('2. Or set environment variables: ADOBE_API_KEY, ADOBE_ORG_ID, ADOBE_ACCESS_TOKEN');
                console.log('3. Get credentials from: https://developer.adobe.com/console');
            }
        }
    }
    
    /**
     * Quick test of data element search in a small sample of rules
     */
    async quickTestDataElement(dataElementName, propertyName = null, maxRules = 10) {
        try {
            console.log(`🔍 QUICK TEST FOR DATA ELEMENT: "${dataElementName}"\n`);
            
            const companies = await this.getCompanies();
            if (companies.length === 0) {
                console.log('❌ No companies found.');
                return;
            }
            
            const company = companies[0];
            const properties = await this.getProperties(company.id);
            if (properties.length === 0) {
                console.log('❌ No properties found.');
                return;
            }
            
            let property;
            if (propertyName) {
                property = properties.find(p => p.attributes.name === propertyName);
                if (!property) {
                    console.log(`❌ Property "${propertyName}" not found.`);
                    return;
                }
            } else {
                property = await this.selectProperty(properties);
                if (!property) {
                    return;
                }
            }
            
            console.log(`🏢 Company: ${company.attributes.name}`);
            console.log(`📋 Property: ${property.attributes.name}\n`);
            
            // Get just a few rules for testing
            console.log(`📜 Fetching first ${maxRules} rules for testing...`);
            const response = await this.makeApiRequest(`/properties/${property.id}/rules?page[size]=${maxRules}`);
            const rules = response.data || [];
            
            console.log(`✅ Testing with ${rules.length} rules\n`);
            
            // Get rule components for these rules
            const allRuleComponents = [];
            for (const rule of rules) {
                console.log(`   Checking rule: ${rule.attributes.name}`);
                const components = await this.getRuleComponents(rule.id);
                if (components && Array.isArray(components)) {
                    allRuleComponents.push(...components);
                }
                await new Promise(resolve => setTimeout(resolve, 50));
            }
            
            console.log(`📊 Testing ${allRuleComponents.length} rule components\n`);
            
            // Check usage
            const ruleUsage = this.checkDataElementInRuleComponents(dataElementName, allRuleComponents);
            
            console.log(`📊 QUICK TEST RESULTS FOR "${dataElementName}":`);
            console.log(`   Found in ${ruleUsage.length} rule components`);
            console.log(`   Status: ${ruleUsage.length > 0 ? '✅ FOUND' : '❌ NOT FOUND IN SAMPLE'}`);
            
            if (ruleUsage.length > 0) {
                console.log('\n📜 Rule Component Usage Details:');
                ruleUsage.forEach((usage, index) => {
                    console.log(`   ${index + 1}. Component: ${usage.componentType}`);
                    console.log(`      Rule ID: ${usage.ruleId}`);
                    console.log(`      Found in: ${usage.foundLocation}`);
                    console.log(`      Pattern: ${usage.matchedPattern}`);
                    console.log('');
                });
            } else {
                console.log(`\n💡 Not found in sample of ${maxRules} rules. Run full analysis to check all rules.`);
            }
            
        } catch (error) {
            console.error('❌ Quick test failed:', error.message);
        }
    }

    /**
     * Check a specific data element across all sources
     */
    async checkSpecificDataElement(dataElementName, propertyName = null) {
        try {
            console.log(`🔍 CHECKING DATA ELEMENT: "${dataElementName}"\n`);
            
            const companies = await this.getCompanies();
            if (companies.length === 0) {
                console.log('❌ No companies found.');
                return;
            }
            
            const company = companies[0];
            const properties = await this.getProperties(company.id);
            if (properties.length === 0) {
                console.log('❌ No properties found.');
                return;
            }
            
            let property;
            
            if (propertyName) {
                // Find the specific property by name
                property = properties.find(p => p.attributes.name === propertyName);
                if (!property) {
                    console.log(`❌ Property "${propertyName}" not found.`);
                    console.log(`📋 Available properties:`);
                    properties.forEach((p, index) => {
                        console.log(`   ${index + 1}. ${p.attributes.name} (${p.id})`);
                    });
                    return;
                }
            } else {
                // Let user select from available properties
                property = await this.selectProperty(properties);
                if (!property) {
                    return;
                }
            }
            
            console.log(`🏢 Company: ${company.attributes.name}`);
            console.log(`📋 Property: ${property.attributes.name}\n`);
            
            const [rules, extensions] = await Promise.all([
                this.getRules(property.id),
                this.getExtensions(property.id)
            ]);
            
            // Get all rule components
            const allRuleComponents = [];
            for (const rule of rules) {
                const components = await this.getRuleComponents(rule.id);
                allRuleComponents.push(...components);
                await new Promise(resolve => setTimeout(resolve, 50));
            }
            
            // Check usage
            const ruleUsage = this.checkDataElementInRuleComponents(dataElementName, allRuleComponents);
            const extensionUsage = this.checkDataElementInExtensions(dataElementName, extensions);
            
            console.log(`📊 RESULTS FOR "${dataElementName}":`);
            console.log(`   Found in Rules: ${ruleUsage.length} components`);
            console.log(`   Found in Extensions: ${extensionUsage.length} extensions`);
            console.log(`   Status: ${(ruleUsage.length > 0 || extensionUsage.length > 0) ? '✅ USED' : '❌ UNUSED'}`);
            
            if (ruleUsage.length > 0) {
                console.log('\n📜 Rule Component Usage:');
                ruleUsage.forEach((usage, index) => {
                    console.log(`   ${index + 1}. Component: ${usage.componentType} (Rule: ${usage.ruleId})`);
                    console.log(`      Found in: ${usage.foundLocation}`);
                    console.log(`      Pattern: ${usage.matchedPattern}`);
                });
            }
            
            if (extensionUsage.length > 0) {
                console.log('\n🔌 Extension Usage:');
                extensionUsage.forEach((usage, index) => {
                    console.log(`   ${index + 1}. Extension: ${usage.extensionName}`);
                    console.log(`      Found in: ${usage.foundLocation}`);
                    console.log(`      Pattern: ${usage.matchedPattern}`);
                });
            }
            
        } catch (error) {
            console.error('❌ Check failed:', error.message);
        }
    }

    /**
     * Get detailed information about a specific rule
     */
    async getRuleDetails(ruleId) {
        try {
            console.log(`\n🔍 FETCHING RULE DETAILS: "${ruleId}"\n`);

            const rule = await this.getRule(ruleId);
            
            if (!rule) {
                console.log(`❌ Rule "${ruleId}" not found.`);
                return;
            }

            // Display basic rule information
            console.log(`📋 RULE INFORMATION:`);
            console.log(`   ID: ${rule.id}`);
            console.log(`   Name: ${rule.attributes.name}`);
            console.log(`   Status: ${rule.attributes.published ? '✅ Published' : '⚠️  Unpublished'}`);
            console.log(`   Created: ${rule.attributes.created_at}`);
            console.log(`   Updated: ${rule.attributes.updated_at}`);
            console.log(`   Order: ${rule.attributes.rule_order}`);
            console.log(`   Dirty: ${rule.attributes.dirty ? 'Yes' : 'No'}`);

            // Get rule components
            console.log(`\n🔧 RULE COMPONENTS:`);
            const components = await this.getRuleComponents(ruleId);
            
            if (components.length === 0) {
                console.log(`   No components found for this rule.`);
            } else {
                console.log(`   Total Components: ${components.length}\n`);
                
                // Group components by type
                const events = components.filter(c => c.attributes.delegate_descriptor_id.includes('::events::'));
                const conditions = components.filter(c => c.attributes.delegate_descriptor_id.includes('::conditions::'));
                const actions = components.filter(c => c.attributes.delegate_descriptor_id.includes('::actions::'));

                if (events.length > 0) {
                    console.log(`   📍 EVENTS (${events.length}):`);
                    events.forEach((event, index) => {
                        console.log(`      ${index + 1}. ${event.attributes.delegate_descriptor_id}`);
                        console.log(`         Name: ${event.attributes.name}`);
                        console.log(`         Order: ${event.attributes.order}`);
                        if (event.attributes.settings) {
                            const settings = JSON.parse(event.attributes.settings);
                            console.log(`         Settings: ${JSON.stringify(settings, null, 10).substring(0, 200)}...`);
                        }
                        console.log('');
                    });
                }

                if (conditions.length > 0) {
                    console.log(`   ❓ CONDITIONS (${conditions.length}):`);
                    conditions.forEach((condition, index) => {
                        console.log(`      ${index + 1}. ${condition.attributes.delegate_descriptor_id}`);
                        console.log(`         Name: ${condition.attributes.name}`);
                        console.log(`         Order: ${condition.attributes.order}`);
                        console.log(`         Negate: ${condition.attributes.negate ? 'Yes' : 'No'}`);
                        if (condition.attributes.settings) {
                            const settings = JSON.parse(condition.attributes.settings);
                            console.log(`         Settings: ${JSON.stringify(settings, null, 10).substring(0, 200)}...`);
                        }
                        console.log('');
                    });
                }

                if (actions.length > 0) {
                    console.log(`   ⚡ ACTIONS (${actions.length}):`);
                    actions.forEach((action, index) => {
                        console.log(`      ${index + 1}. ${action.attributes.delegate_descriptor_id}`);
                        console.log(`         Name: ${action.attributes.name}`);
                        console.log(`         Order: ${action.attributes.order}`);
                        console.log(`         Timeout: ${action.attributes.timeout}ms`);
                        console.log(`         Delay Next: ${action.attributes.delay_next ? 'Yes' : 'No'}`);
                        if (action.attributes.settings) {
                            const settings = JSON.parse(action.attributes.settings);
                            console.log(`         Settings: ${JSON.stringify(settings, null, 10).substring(0, 300)}...`);
                        }
                        console.log('');
                    });
                }
            }

            // Check for data element usage in this rule
            console.log(`\n🔍 DATA ELEMENT USAGE IN THIS RULE:`);
            const allComponentsStr = JSON.stringify(components.map(c => c.attributes.settings));
            const dataElementMatches = allComponentsStr.match(/%[^%]+%/g);
            
            if (dataElementMatches && dataElementMatches.length > 0) {
                const uniqueDataElements = [...new Set(dataElementMatches)];
                console.log(`   Found ${uniqueDataElements.length} unique data element references:`);
                uniqueDataElements.forEach((element, index) => {
                    console.log(`      ${index + 1}. ${element}`);
                });
            } else {
                console.log(`   No data element references found in this rule.`);
            }

            // Save detailed rule information
            const ruleDetails = {
                rule: rule,
                components: components,
                dataElementReferences: dataElementMatches ? [...new Set(dataElementMatches)] : []
            };

            const fileName = `../outputs/rule_details/rule_details_${ruleId}.json`;
            const fs = require('fs');
            fs.writeFileSync(fileName, JSON.stringify(ruleDetails, null, 2));
            console.log(`\n✅ Detailed rule information saved to: outputs/rule_details/rule_details_${ruleId}.json`);

        } catch (error) {
            console.error('❌ Failed to get rule details:', error.message);
        }
    }

    /**
     * List all rules in a selected property
     */
    async listAllRules(propertyName = null) {
        try {
            console.log(`\n📋 LISTING ALL RULES\n`);

            // Get the company and property
            const companies = await this.getCompanies();
            const company = companies[0];
            const properties = await this.getProperties(company.id);
            
            let property;
            
            if (propertyName) {
                // Find the specific property by name
                property = properties.find(p => p.attributes.name === propertyName);
                if (!property) {
                    console.log(`❌ Property "${propertyName}" not found.`);
                    console.log(`📋 Available properties:`);
                    properties.forEach((p, index) => {
                        console.log(`   ${index + 1}. ${p.attributes.name} (${p.id})`);
                    });
                    return;
                }
            } else {
                // Let user select from available properties
                property = await this.selectProperty(properties);
                if (!property) {
                    return;
                }
            }

            console.log(`🏢 Company: ${company.attributes.name}`);
            console.log(`📋 Property: ${property.attributes.name}\n`);

            // Get all rules
            const rules = await this.getRules(property.id);
            
            console.log(`📊 RULES SUMMARY:`);
            console.log(`   Total Rules: ${rules.length}\n`);

            // Group rules by status
            const publishedRules = rules.filter(r => r.attributes.published);
            const unpublishedRules = rules.filter(r => !r.attributes.published);
            const dirtyRules = rules.filter(r => r.attributes.dirty);

            console.log(`✅ Published: ${publishedRules.length}`);
            console.log(`⚠️  Unpublished: ${unpublishedRules.length}`);
            console.log(`🔄 Dirty (has changes): ${dirtyRules.length}\n`);

            console.log(`📜 ALL RULES:`);
            console.log(`${'#'.padStart(4)} | ${'ID'.padEnd(35)} | ${'Name'.padEnd(50)} | ${'Status'.padEnd(12)} | ${'Updated'.padEnd(10)}`);
            console.log(`${'-'.repeat(4)} | ${'-'.repeat(35)} | ${'-'.repeat(50)} | ${'-'.repeat(12)} | ${'-'.repeat(10)}`);

            rules.forEach((rule, index) => {
                const status = rule.attributes.published ? '✅ Published' : 
                              rule.attributes.dirty ? '🔄 Dirty' : '⚠️  Draft';
                const updatedDate = rule.attributes.updated_at.substring(0, 10);
                const truncatedName = rule.attributes.name.length > 50 ? 
                                    rule.attributes.name.substring(0, 47) + '...' : 
                                    rule.attributes.name;

                console.log(`${String(index + 1).padStart(4)} | ${rule.id} | ${truncatedName.padEnd(50)} | ${status.padEnd(12)} | ${updatedDate}`);
            });

            // Save rules list to file
            const rulesData = {
                property: {
                    id: property.id,
                    name: property.attributes.name
                },
                summary: {
                    total: rules.length,
                    published: publishedRules.length,
                    unpublished: unpublishedRules.length,
                    dirty: dirtyRules.length
                },
                rules: rules.map(rule => ({
                    id: rule.id,
                    name: rule.attributes.name,
                    published: rule.attributes.published,
                    dirty: rule.attributes.dirty,
                    created_at: rule.attributes.created_at,
                    updated_at: rule.attributes.updated_at,
                    created_by: rule.attributes.created_by_display_name,
                    updated_by: rule.attributes.updated_by_display_name
                }))
            };

            const fileName = '../outputs/analysis_results/southwest_rules_list.json';
            const fs = require('fs');
            fs.writeFileSync(fileName, JSON.stringify(rulesData, null, 2));
            console.log(`\n✅ Rules list saved to: outputs/analysis_results/southwest_rules_list.json`);
            console.log(`\nTo get details about a specific rule, use:`);
            console.log(`   node reactorApiChecker.js --rule "RULE_ID"`);

        } catch (error) {
            console.error('❌ Failed to list rules:', error.message);
        }
    }

    /**
     * List all available properties for selection
     */
    async listProperties() {
        try {
            console.log(`\n📋 LISTING ALL PROPERTIES\n`);

            const companies = await this.getCompanies();
            if (companies.length === 0) {
                console.log('❌ No companies found.');
                return;
            }

            const company = companies[0];
            console.log(`🏢 Company: ${company.attributes.name} (${company.id})\n`);

            const properties = await this.getProperties(company.id);
            
            console.log(`📊 PROPERTIES SUMMARY:`);
            console.log(`   Total Properties: ${properties.length}\n`);

            console.log(`📋 ALL PROPERTIES:`);
            console.log(`${'#'.padStart(4)} | ${'ID'.padEnd(35)} | ${'Name'.padEnd(60)} | ${'Platform'.padEnd(15)} | ${'Status'.padEnd(12)}`);
            console.log(`${'-'.repeat(4)} | ${'-'.repeat(35)} | ${'-'.repeat(60)} | ${'-'.repeat(15)} | ${'-'.repeat(12)}`);

            properties.forEach((property, index) => {
                const status = property.attributes.status || 'Unknown';
                const platform = property.attributes.platform || 'web';
                const truncatedName = property.attributes.name.length > 60 ? 
                                    property.attributes.name.substring(0, 57) + '...' : 
                                    property.attributes.name;

                console.log(`${String(index + 1).padStart(4)} | ${property.id} | ${truncatedName.padEnd(60)} | ${platform.padEnd(15)} | ${status.padEnd(12)}`);
            });

            console.log(`\n💡 Use these property names with other commands:`);
            console.log(`   node reactorApiChecker.js --analyze --property "Property Name"`);
            console.log(`   node reactorApiChecker.js --list-rules --property "Property Name"`);

        } catch (error) {
            console.error('❌ Failed to list properties:', error.message);
        }
    }
}

// Create credentials template
function createCredentialsTemplate() {
    const template = {
        "apiKey": "YOUR_API_KEY_HERE",
        "orgId": "YOUR_ORG_ID_HERE", 
        "accessToken": "YOUR_ACCESS_TOKEN_HERE",
        "note": "Get these from Adobe Developer Console: https://developer.adobe.com/console"
    };
    
    fs.writeFileSync('../config/adobe-credentials-template.json', JSON.stringify(template, null, 2));
    console.log('📄 Created config/adobe-credentials-template.json');
    console.log('   Please copy this to config/adobe-credentials.json and add your actual credentials');
}

// Command line interface
if (require.main === module) {
    const args = process.argv.slice(2);
    const checker = new ReactorApiChecker();
    
    if (args.includes('--help') || args.includes('-h')) {
        console.log(`
🔍 REACTOR API DATA ELEMENT CHECKER

Usage: node reactorApiChecker.js [options]

Options:
  --analyze                 Perform comprehensive analysis of all data elements
  --check <element>         Check specific data element usage
  --quick-test <element>    Quick test data element in sample of rules
  --list-properties        List all available properties
  --list-rules             List all rules in a property
  --rule <ruleId>          Get detailed information about a specific rule
  --property <name>        Specify property name (optional, will prompt if not provided)
  --setup-credentials      Create credentials template file
  --help, -h               Show this help message

Setup:
  1. Get API credentials from Adobe Developer Console
  2. Set environment variables OR create config/adobe-credentials.json
  3. Run analysis from project root directory

Environment Variables:
  ADOBE_API_KEY            Your API key (Client ID)
  ADOBE_ORG_ID            Your organization ID  
  ADOBE_ACCESS_TOKEN      Your access token (expires every 24h)

Examples:
  node scripts/reactorApiChecker.js --setup-credentials
  node scripts/reactorApiChecker.js --list-properties
  node scripts/reactorApiChecker.js --analyze
  node scripts/reactorApiChecker.js --analyze --property "Southwest .com and swabiz"
  node scripts/reactorApiChecker.js --check "hostname" --property "SWA Getaways UI"
  node scripts/reactorApiChecker.js --quick-test "search.packagetype" --property "SWA Getaways UI"
  node scripts/reactorApiChecker.js --list-rules --property "Southwest .com and swabiz"
  node scripts/reactorApiChecker.js --rule "RLd02d80e6f5844f19a0d3a3cb15996e2a"
        `);
        process.exit(0);
    }
    
    if (args.includes('--setup-credentials')) {
        createCredentialsTemplate();
        process.exit(0);
    }
    
    // Get property name if provided
    const propertyName = args.includes('--property') ? 
        args[args.indexOf('--property') + 1] : null;
    
    if (args.includes('--list-properties')) {
        checker.listProperties();
    } else if (args.includes('--check')) {
        const checkIndex = args.indexOf('--check');
        const elementName = args[checkIndex + 1];
        if (!elementName) {
            console.error('❌ Please provide a data element name to check');
            process.exit(1);
        }
        
        checker.checkSpecificDataElement(elementName, propertyName);
    } else if (args.includes('--quick-test')) {
        const testIndex = args.indexOf('--quick-test');
        const elementName = args[testIndex + 1];
        if (!elementName) {
            console.error('❌ Please provide a data element name to test');
            process.exit(1);
        }
        
        checker.quickTestDataElement(elementName, propertyName);
    } else if (args.includes('--rule')) {
        const ruleIndex = args.indexOf('--rule');
        const ruleId = args[ruleIndex + 1];
        if (!ruleId) {
            console.error('❌ Please provide a rule ID to fetch');
            process.exit(1);
        }
        
        checker.getRuleDetails(ruleId);
    } else if (args.includes('--list-rules')) {
        checker.listAllRules(propertyName);
    } else if (args.includes('--analyze')) {
        checker.performComprehensiveAnalysis(propertyName);
    } else {
        console.log('Use --help for usage information');
        console.log('Quick setup: node reactorApiChecker.js --setup-credentials');
        console.log('List properties: node reactorApiChecker.js --list-properties');
    }
}

module.exports = ReactorApiChecker;
