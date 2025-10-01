#!/usr/bin/env python3
"""
Data_a Audit Tool for Adobe Launch

This script connects to the Adobe Launch Reactor API to search for and document
all references to the 'data_a' variable across tag manager components.
It provides comprehensive searching and reporting capabilities specifically
focused on data_a usage patterns.

COMPREHENSIVE ENDPOINT COVERAGE:
- /properties/{PROPERTY_ID}/data_elements - All data elements
- /properties/{PROPERTY_ID}/rules - All rules  
- /rules/{RULE_ID}/rule_components - All rule components (actions, conditions, events)
- /properties/{PROPERTY_ID}/extensions - All extensions

ENHANCED NESTED STRUCTURE SEARCHING:
- Deep analysis of rule component settings objects
- Specific parsing of customSetup.source JavaScript code
- Detailed examination of trackerProperties (eVars, props, etc.)
- Recursive search through all nested objects and arrays
- Line-by-line analysis of JavaScript code within customSetup

This ensures complete coverage of all possible locations where data_a 
references might exist within Adobe Launch properties, including deeply
nested configuration objects and JavaScript code blocks.
"""

import json
import requests
from typing import Dict, List, Optional
import sys
import os
from datetime import datetime


class AdobeLaunchClient:
    """Client for interacting with Adobe Launch Reactor API"""
    
    def __init__(self, credentials_file: str):
        """Initialize the client with credentials from JSON file"""
        self.base_url = "https://reactor.adobe.io"
        self.credentials = self._load_credentials(credentials_file)
        self.headers = self._build_headers()
    
    def _load_credentials(self, credentials_file: str) -> Dict:
        """Load API credentials from JSON file"""
        try:
            with open(credentials_file, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            raise Exception(f"Credentials file not found: {credentials_file}")
        except json.JSONDecodeError:
            raise Exception(f"Invalid JSON in credentials file: {credentials_file}")
    
    def _build_headers(self) -> Dict[str, str]:
        """Build headers for API requests"""
        return {
            'Authorization': f'Bearer {self.credentials["accessToken"]}',
            'x-api-key': self.credentials["apiKey"],
            'x-gw-ims-org-id': self.credentials["orgId"],
            'Content-Type': 'application/vnd.api+json',
            'Accept': 'application/vnd.api+json;revision=1'
        }
    
    def test_connection(self) -> bool:
        """Test the API connection"""
        try:
            # Test connection by getting companies first
            response = requests.get(f"{self.base_url}/companies", headers=self.headers)
            if response.status_code == 200:
                print("✅ Successfully connected to Adobe Launch Reactor API")
                return True
            else:
                print(f"❌ Connection failed. Status code: {response.status_code}")
                print(f"Response: {response.text}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"❌ Connection error: {str(e)}")
            return False
    
    def get_companies(self) -> List[Dict]:
        """Retrieve all companies for the organization"""
        try:
            response = requests.get(f"{self.base_url}/companies", headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            companies = data.get('data', [])
            
            print(f"🏢 Found {len(companies)} companies")
            return companies
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error retrieving companies: {str(e)}")
            return []
    
    def get_properties(self) -> List[Dict]:
        """Retrieve all properties for the organization"""
        try:
            # First get companies
            companies = self.get_companies()
            if not companies:
                return []
            
            all_properties = []
            
            # Get properties for each company
            for company in companies:
                company_id = company.get('id')
                print(f"📋 Getting properties for company: {company.get('attributes', {}).get('name', company_id)}")
                
                response = requests.get(
                    f"{self.base_url}/companies/{company_id}/properties",
                    headers=self.headers
                )
                response.raise_for_status()
                
                data = response.json()
                properties = data.get('data', [])
                all_properties.extend(properties)
            
            print(f"📋 Found {len(all_properties)} total properties")
            return all_properties
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error retrieving properties: {str(e)}")
            return []
    
    def get_property_details(self, property_id: str) -> Optional[Dict]:
        """Get detailed information about a specific property"""
        try:
            response = requests.get(f"{self.base_url}/properties/{property_id}", headers=self.headers)
            response.raise_for_status()
            
            data = response.json()
            return data.get('data', {})
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error retrieving property details for {property_id}: {str(e)}")
            return None
    
    def get_property_rules(self, property_id: str) -> List[Dict]:
        """Get all rules for a specific property with pagination support"""
        all_rules = []
        page_size = 100  # Adobe Launch API default page size
        page_number = 1
        
        try:
            while True:
                print(f"  📄 Fetching rules page {page_number}...")
                
                params = {
                    'page[size]': page_size,
                    'page[number]': page_number
                }
                
                response = requests.get(
                    f"{self.base_url}/properties/{property_id}/rules",
                    headers=self.headers,
                    params=params
                )
                response.raise_for_status()
                
                data = response.json()
                page_data = data.get('data', [])
                
                if not page_data:
                    break
                
                all_rules.extend(page_data)
                print(f"  ✅ Retrieved {len(page_data)} rules (total so far: {len(all_rules)})")
                
                # Check if there are more pages
                meta = data.get('meta', {})
                pagination = meta.get('pagination', {})
                
                if page_number >= pagination.get('total_pages', 1):
                    break
                
                page_number += 1
            
            print(f"📋 Total rules retrieved: {len(all_rules)}")
            return all_rules
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error retrieving rules for property {property_id}: {str(e)}")
            return all_rules  # Return what we have so far
    
    def get_property_data_elements(self, property_id: str) -> List[Dict]:
        """Get all data elements for a specific property with pagination support"""
        all_data_elements = []
        page_size = 100  # Adobe Launch API default page size
        page_number = 1
        
        try:
            while True:
                print(f"  📄 Fetching data elements page {page_number}...")
                
                params = {
                    'page[size]': page_size,
                    'page[number]': page_number
                }
                
                response = requests.get(
                    f"{self.base_url}/properties/{property_id}/data_elements",
                    headers=self.headers,
                    params=params
                )
                response.raise_for_status()
                
                data = response.json()
                page_data = data.get('data', [])
                
                if not page_data:
                    break
                
                all_data_elements.extend(page_data)
                print(f"  ✅ Retrieved {len(page_data)} data elements (total so far: {len(all_data_elements)})")
                
                # Check if there are more pages
                meta = data.get('meta', {})
                pagination = meta.get('pagination', {})
                
                if page_number >= pagination.get('total_pages', 1):
                    break
                
                page_number += 1
            
            print(f"📋 Total data elements retrieved: {len(all_data_elements)}")
            return all_data_elements
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error retrieving data elements for property {property_id}: {str(e)}")
            return all_data_elements  # Return what we have so far
    
    def get_property_extensions(self, property_id: str) -> List[Dict]:
        """Get all extensions for a specific property"""
        try:
            response = requests.get(
                f"{self.base_url}/properties/{property_id}/extensions",
                headers=self.headers
            )
            response.raise_for_status()
            
            data = response.json()
            return data.get('data', [])
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error retrieving extensions for property {property_id}: {str(e)}")
            return []
    
    def get_rule_components(self, rule_id: str) -> List[Dict]:
        """Get all rule components (actions, conditions, events) for a specific rule"""
        try:
            response = requests.get(
                f"{self.base_url}/rules/{rule_id}/rule_components",
                headers=self.headers
            )
            response.raise_for_status()
            
            data = response.json()
            return data.get('data', [])
            
        except requests.exceptions.RequestException as e:
            print(f"❌ Error retrieving rule components for rule {rule_id}: {str(e)}")
            return []


class DataAAuditor:
    """Specialized auditor for finding data_a variable references in Adobe Launch properties"""
    
    def __init__(self, client: AdobeLaunchClient):
        self.client = client
    
    def find_data_a_references(self, property_id: str) -> Dict:
        """Find all references to 'data_a' variable in a property"""
        print(f"\n🔍 Searching for 'data_a' references in property: {property_id}")
        
        # Get property details first
        property_details = self.client.get_property_details(property_id)
        if not property_details:
            return {"error": "Could not retrieve property details"}
        
        property_name = property_details.get('attributes', {}).get('name', 'Unknown')
        print(f"📋 Property: {property_name}")
        
        # Initialize results
        data_a_references = {
            "property_id": property_id,
            "property_name": property_name,
            "search_timestamp": datetime.now().isoformat(),
            "search_term": "data_a",
            "references_found": {
                "data_elements": [],
                "rules": [],
                "rule_components": [],
                "extensions": [],
                "total_count": 0
            }
        }
        
        # Search in data elements
        print("🔍 Searching data elements...")
        data_elements = self.client.get_property_data_elements(property_id)
        data_a_references["references_found"]["data_elements"] = self._search_data_a_in_components(
            data_elements, "data_element"
        )
        
        # Search in rules
        print("🔍 Searching rules...")
        rules = self.client.get_property_rules(property_id)
        data_a_references["references_found"]["rules"] = self._search_data_a_in_components(
            rules, "rule"
        )
        
        # Search in rule components (actions, conditions, events)
        print("🔍 Searching rule components (actions, conditions, events)...")
        all_rule_components = []
        for rule in rules:
            rule_id = rule.get('id')
            rule_name = rule.get('attributes', {}).get('name', 'Unnamed')
            print(f"  📋 Getting components for rule: {rule_name}")
            
            rule_components = self.client.get_rule_components(rule_id)
            # Add rule context to each component for better tracking
            for component in rule_components:
                component['parent_rule_id'] = rule_id
                component['parent_rule_name'] = rule_name
            all_rule_components.extend(rule_components)
        
        data_a_references["references_found"]["rule_components"] = self._search_data_a_in_components(
            all_rule_components, "rule_component"
        )
        
        # Search in extensions
        print("🔍 Searching extensions...")
        extensions = self.client.get_property_extensions(property_id)
        data_a_references["references_found"]["extensions"] = self._search_data_a_in_components(
            extensions, "extension"
        )
        
        # Calculate total count
        total_count = (
            len(data_a_references["references_found"]["data_elements"]) +
            len(data_a_references["references_found"]["rules"]) +
            len(data_a_references["references_found"]["rule_components"]) +
            len(data_a_references["references_found"]["extensions"])
        )
        data_a_references["references_found"]["total_count"] = total_count
        
        print(f"📊 Found {total_count} references to 'data_a'")
        
        return data_a_references
    
    def _search_data_a_in_components(self, components: List[Dict], component_type: str) -> List[Dict]:
        """Search for 'data_a' references in a list of components"""
        references = []
        total_components = len(components)
        
        print(f"  🔍 Scanning {total_components} {component_type}s for 'data_a' references...")
        
        for i, component in enumerate(components, 1):
            # Progress indicator for large datasets
            if total_components > 50 and i % 100 == 0:
                print(f"    📊 Progress: {i}/{total_components} {component_type}s scanned...")
            
            component_id = component.get('id', 'N/A')
            attributes = component.get('attributes', {})
            component_name = attributes.get('name', 'Unnamed')
            
            # Convert component to string for searching
            component_str = json.dumps(component, indent=2).lower()
            
            # Comprehensive search patterns for data_a variable
            search_patterns = [
                'data_a',
                'data_a.',
                'data_a[',
                '"data_a"',
                "'data_a'",
                'window.data_a',
                'digitaldata.data_a',
                '_satellite.getvar("data_a")',
                '_satellite.getvar(\'data_a\')',
                'data_a\\.',  # Escaped dot
                'data_a\\[',  # Escaped bracket
                'data_a\\u',  # Unicode references
                '\\bdata_a\\b',  # Word boundary
                '%data_a%',  # Token format
                '{{data_a}}',  # Mustache template
                'data_a:',  # Object property
                'data_a =',  # Assignment
                'data_a=='  # Comparison
            ]
            
            found_patterns = []
            found_contexts = []
            
            for pattern in search_patterns:
                if pattern in component_str:
                    found_patterns.append(pattern)
                    
                    # Extract context around the match for better understanding
                    import re
                    matches = re.finditer(re.escape(pattern), component_str)
                    for match in matches:
                        start = max(0, match.start() - 50)
                        end = min(len(component_str), match.end() + 50)
                        context = component_str[start:end].strip()
                        if context not in found_contexts:
                            found_contexts.append(context)
            
            if found_patterns:
                # Get more detailed information based on component type
                reference_info = {
                    "component_id": component_id,
                    "component_name": component_name,
                    "component_type": component_type,
                    "found_patterns": found_patterns,
                    "contexts": found_contexts[:5],  # Limit to first 5 contexts
                    "created_at": attributes.get('created_at', 'N/A'),
                    "updated_at": attributes.get('updated_at', 'N/A')
                }
                
                # Add component-specific details
                if component_type == "data_element":
                    reference_info["delegate_descriptor_id"] = attributes.get('delegate_descriptor_id', 'N/A')
                    reference_info["default_value"] = attributes.get('default_value', 'N/A')
                    reference_info["settings"] = attributes.get('settings', {})
                    
                    # Parse settings if it's a string
                    settings = attributes.get('settings', {})
                    if isinstance(settings, str):
                        try:
                            reference_info["parsed_settings"] = json.loads(settings)
                        except:
                            reference_info["parsed_settings"] = {"raw": settings}
                    else:
                        reference_info["parsed_settings"] = settings
                        
                elif component_type == "rule":
                    reference_info["status"] = attributes.get('status', 'N/A')
                    
                elif component_type == "rule_component":
                    reference_info["delegate_descriptor_id"] = attributes.get('delegate_descriptor_id', 'N/A')
                    reference_info["negate"] = attributes.get('negate', False)
                    reference_info["order"] = attributes.get('order', 'N/A')
                    reference_info["settings"] = attributes.get('settings', {})
                    reference_info["parent_rule_id"] = component.get('parent_rule_id', 'N/A')
                    reference_info["parent_rule_name"] = component.get('parent_rule_name', 'N/A')
                    
                    # Parse settings if it's a string
                    settings = attributes.get('settings', {})
                    if isinstance(settings, str):
                        try:
                            reference_info["parsed_settings"] = json.loads(settings)
                        except:
                            reference_info["parsed_settings"] = {"raw": settings}
                    else:
                        reference_info["parsed_settings"] = settings
                    
                    # Enhanced search within rule component settings
                    reference_info["data_a_locations"] = self._find_data_a_in_rule_component_settings(settings)
                    
                    # Determine component subtype (action, condition, event)
                    delegate_id = attributes.get('delegate_descriptor_id', '')
                    if 'action' in delegate_id.lower():
                        reference_info["component_subtype"] = "action"
                    elif 'condition' in delegate_id.lower():
                        reference_info["component_subtype"] = "condition"
                    elif 'event' in delegate_id.lower():
                        reference_info["component_subtype"] = "event"
                    else:
                        reference_info["component_subtype"] = "unknown"
                        
                elif component_type == "extension":
                    reference_info["display_name"] = attributes.get('display_name', 'N/A')
                    reference_info["version"] = attributes.get('version', 'N/A')
                
                references.append(reference_info)
                
                print(f"  ✅ Found 'data_a' in {component_type}: {component_name} (ID: {component_id})")
                print(f"     Patterns: {', '.join(found_patterns)}")
                
                # Show nested structure details for rule components
                if component_type == "rule_component" and "data_a_locations" in reference_info:
                    locations = reference_info["data_a_locations"]
                    if locations["total_nested_references"] > 0:
                        print(f"     🔍 Nested references found: {locations['total_nested_references']}")
                        if locations["found_in_custom_setup"]:
                            print(f"        📝 CustomSetup: {len(locations['custom_setup_references'])} references")
                        if locations["found_in_tracker_properties"]:
                            print(f"        📊 TrackerProperties: {len(locations['tracker_property_references'])} references")
                        if locations["found_in_other_settings"]:
                            print(f"        ⚙️ Other Settings: {len(locations['other_setting_references'])} references")
        
        print(f"  📊 Scan complete: {len(references)} references found in {total_components} {component_type}s")
        return references
    
    def _find_data_a_in_rule_component_settings(self, settings) -> Dict:
        """Specifically search for data_a references within rule component settings"""
        data_a_locations = {
            "found_in_custom_setup": False,
            "found_in_tracker_properties": False,
            "found_in_other_settings": False,
            "custom_setup_references": [],
            "tracker_property_references": [],
            "other_setting_references": [],
            "total_nested_references": 0
        }
        
        try:
            # Parse settings if it's a string
            if isinstance(settings, str):
                try:
                    parsed_settings = json.loads(settings)
                except:
                    # If parsing fails, search the raw string
                    if 'data_a' in settings.lower():
                        data_a_locations["found_in_other_settings"] = True
                        data_a_locations["other_setting_references"].append({
                            "location": "raw_settings_string",
                            "context": settings[:200] + "..." if len(settings) > 200 else settings
                        })
                        data_a_locations["total_nested_references"] += 1
                    return data_a_locations
            else:
                parsed_settings = settings
            
            # Search in customSetup object
            if isinstance(parsed_settings, dict) and 'customSetup' in parsed_settings:
                custom_setup = parsed_settings['customSetup']
                if isinstance(custom_setup, dict):
                    # Search in customSetup.source (JavaScript code)
                    if 'source' in custom_setup:
                        source_code = str(custom_setup['source']).lower()
                        if 'data_a' in source_code:
                            data_a_locations["found_in_custom_setup"] = True
                            
                            # Find specific lines containing data_a
                            lines = source_code.split('\n')
                            for i, line in enumerate(lines):
                                if 'data_a' in line:
                                    data_a_locations["custom_setup_references"].append({
                                        "line_number": i + 1,
                                        "line_content": line.strip(),
                                        "context": "customSetup.source"
                                    })
                                    data_a_locations["total_nested_references"] += 1
                    
                    # Search other customSetup properties
                    for key, value in custom_setup.items():
                        if key != 'source' and isinstance(value, str) and 'data_a' in str(value).lower():
                            data_a_locations["found_in_custom_setup"] = True
                            data_a_locations["custom_setup_references"].append({
                                "property": f"customSetup.{key}",
                                "value": str(value)[:100] + "..." if len(str(value)) > 100 else str(value),
                                "context": f"customSetup.{key}"
                            })
                            data_a_locations["total_nested_references"] += 1
            
            # Search in trackerProperties
            if isinstance(parsed_settings, dict) and 'trackerProperties' in parsed_settings:
                tracker_props = parsed_settings['trackerProperties']
                if isinstance(tracker_props, dict):
                    # Search in eVars
                    if 'eVars' in tracker_props and isinstance(tracker_props['eVars'], list):
                        for evar in tracker_props['eVars']:
                            if isinstance(evar, dict):
                                for key, value in evar.items():
                                    if isinstance(value, str) and 'data_a' in value.lower():
                                        data_a_locations["found_in_tracker_properties"] = True
                                        data_a_locations["tracker_property_references"].append({
                                            "type": "eVar",
                                            "name": evar.get('name', 'unknown'),
                                            "property": key,
                                            "value": value,
                                            "context": f"trackerProperties.eVars.{key}"
                                        })
                                        data_a_locations["total_nested_references"] += 1
                    
                    # Search in props
                    if 'props' in tracker_props and isinstance(tracker_props['props'], list):
                        for prop in tracker_props['props']:
                            if isinstance(prop, dict):
                                for key, value in prop.items():
                                    if isinstance(value, str) and 'data_a' in value.lower():
                                        data_a_locations["found_in_tracker_properties"] = True
                                        data_a_locations["tracker_property_references"].append({
                                            "type": "prop",
                                            "name": prop.get('name', 'unknown'),
                                            "property": key,
                                            "value": value,
                                            "context": f"trackerProperties.props.{key}"
                                        })
                                        data_a_locations["total_nested_references"] += 1
                    
                    # Search other tracker properties
                    for key, value in tracker_props.items():
                        if key not in ['eVars', 'props'] and isinstance(value, str) and 'data_a' in value.lower():
                            data_a_locations["found_in_tracker_properties"] = True
                            data_a_locations["tracker_property_references"].append({
                                "property": f"trackerProperties.{key}",
                                "value": value,
                                "context": f"trackerProperties.{key}"
                            })
                            data_a_locations["total_nested_references"] += 1
            
            # Search in other top-level settings properties
            if isinstance(parsed_settings, dict):
                for key, value in parsed_settings.items():
                    if key not in ['customSetup', 'trackerProperties']:
                        # Recursively search nested objects and arrays
                        nested_refs = self._search_nested_object_for_data_a(value, f"settings.{key}")
                        if nested_refs:
                            data_a_locations["found_in_other_settings"] = True
                            data_a_locations["other_setting_references"].extend(nested_refs)
                            data_a_locations["total_nested_references"] += len(nested_refs)
        
        except Exception as e:
            # If there's any error in parsing, fall back to basic string search
            settings_str = str(settings).lower()
            if 'data_a' in settings_str:
                data_a_locations["found_in_other_settings"] = True
                data_a_locations["other_setting_references"].append({
                    "location": "fallback_string_search",
                    "context": f"Error parsing settings: {str(e)[:100]}",
                    "raw_match": True
                })
                data_a_locations["total_nested_references"] += 1
        
        return data_a_locations
    
    def _search_nested_object_for_data_a(self, obj, path: str) -> List[Dict]:
        """Recursively search nested objects/arrays for data_a references"""
        references = []
        
        try:
            if isinstance(obj, dict):
                for key, value in obj.items():
                    current_path = f"{path}.{key}"
                    if isinstance(value, str) and 'data_a' in value.lower():
                        references.append({
                            "property": current_path,
                            "value": value[:100] + "..." if len(value) > 100 else value,
                            "context": current_path
                        })
                    elif isinstance(value, (dict, list)):
                        # Recursively search nested structures
                        nested_refs = self._search_nested_object_for_data_a(value, current_path)
                        references.extend(nested_refs)
            
            elif isinstance(obj, list):
                for i, item in enumerate(obj):
                    current_path = f"{path}[{i}]"
                    if isinstance(item, str) and 'data_a' in item.lower():
                        references.append({
                            "property": current_path,
                            "value": item[:100] + "..." if len(item) > 100 else item,
                            "context": current_path
                        })
                    elif isinstance(item, (dict, list)):
                        # Recursively search nested structures
                        nested_refs = self._search_nested_object_for_data_a(item, current_path)
                        references.extend(nested_refs)
            
            elif isinstance(obj, str) and 'data_a' in obj.lower():
                references.append({
                    "property": path,
                    "value": obj[:100] + "..." if len(obj) > 100 else obj,
                    "context": path
                })
        
        except Exception:
            # If there's any error, skip this object
            pass
        
        return references

    def audit_all_properties_for_data_a(self, properties: List[Dict]) -> Dict:
        """Audit all properties for data_a references"""
        print("\n🌍 Auditing ALL properties for 'data_a' references...")
        
        all_results = {
            "audit_timestamp": datetime.now().isoformat(),
            "search_term": "data_a",
            "total_properties": len(properties),
            "properties_with_data_a": 0,
            "total_references_found": 0,
            "property_results": []
        }
        
        for i, prop in enumerate(properties, 1):
            property_id = prop.get('id')
            property_name = prop.get('attributes', {}).get('name', 'Unknown')
            
            print(f"\n📋 [{i}/{len(properties)}] Auditing property: {property_name}")
            
            # Search for data_a in this property
            property_results = self.find_data_a_references(property_id)
            
            if property_results.get("references_found", {}).get("total_count", 0) > 0:
                all_results["properties_with_data_a"] += 1
                all_results["total_references_found"] += property_results["references_found"]["total_count"]
            
            all_results["property_results"].append(property_results)
        
        return all_results

    def print_property_summary(self, properties: List[Dict]):
        """Print a summary of all properties"""
        print("\n📊 Property Summary:")
        print("-" * 80)
        
        for prop in properties:
            attrs = prop.get('attributes', {})
            print(f"ID: {prop.get('id', 'N/A')}")
            print(f"Name: {attrs.get('name', 'N/A')}")
            print(f"Platform: {attrs.get('platform', 'N/A')}")
            print(f"Status: {attrs.get('status', 'N/A')}")
            print(f"Created: {attrs.get('created_at', 'N/A')}")
            print("-" * 40)


class PropertyAuditor:
    """General property auditor for various audit tasks"""
    
    def __init__(self, client: AdobeLaunchClient):
        self.client = client
    
    def audit_pixel_rules_conditions(self, property_id: str) -> Dict:
        """Audit all Pixel rules for required conditions"""
        print(f"\n🔍 Auditing Pixel rules in property: {property_id}")
        
        # Get property details first
        property_details = self.client.get_property_details(property_id)
        if not property_details:
            return {"error": "Could not retrieve property details"}
        
        property_name = property_details.get('attributes', {}).get('name', 'Unknown')
        print(f"📋 Property: {property_name}")
        
        # Get all rules for the property
        print("🔍 Retrieving all rules...")
        rules = self.client.get_property_rules(property_id)
        
        # Filter for Pixel rules (rules containing "pixel" in their name)
        pixel_rules = []
        for rule in rules:
            rule_name = rule.get('attributes', {}).get('name', '').lower()
            if 'pixel' in rule_name:
                pixel_rules.append(rule)
        
        print(f"📊 Found {len(pixel_rules)} Pixel rules out of {len(rules)} total rules")
        
        # Initialize results
        audit_results = {
            "property_id": property_id,
            "property_name": property_name,
            "audit_timestamp": datetime.now().isoformat(),
            "total_rules": len(rules),
            "pixel_rules_count": len(pixel_rules),
            "audit_results": [],
            "summary": {
                "total_with_both_conditions": 0,
                "total_with_onetrust_condition": 0,
                "total_with_cookie_condition": 0
            }
        }
        
        # Audit each pixel rule
        for i, rule in enumerate(pixel_rules, 1):
            rule_id = rule.get('id')
            rule_name = rule.get('attributes', {}).get('name', 'Unnamed')
            
            print(f"  📋 [{i}/{len(pixel_rules)}] Auditing rule: {rule_name}")
            
            # Get rule components (conditions, events, actions)
            rule_components = self.client.get_rule_components(rule_id)
            
            # Check for required conditions
            onetrust_condition = self._check_onetrust_condition(rule_components)
            cookie_condition = self._check_cookie_opt_out_condition(rule_components)
            
            both_conditions = onetrust_condition["found"] and cookie_condition["found"]
            
            # Build result for this rule
            rule_result = {
                "rule_id": rule_id,
                "rule_name": rule_name,
                "has_onetrust_condition": onetrust_condition["found"],
                "has_cookie_opt_out_condition": cookie_condition["found"],
                "both_conditions_present": both_conditions,
                "onetrust_details": onetrust_condition,
                "cookie_details": cookie_condition
            }
            
            audit_results["audit_results"].append(rule_result)
            
            # Update summary counts
            if onetrust_condition["found"]:
                audit_results["summary"]["total_with_onetrust_condition"] += 1
            if cookie_condition["found"]:
                audit_results["summary"]["total_with_cookie_condition"] += 1
            if both_conditions:
                audit_results["summary"]["total_with_both_conditions"] += 1
        
        return audit_results
    
    def _check_onetrust_condition(self, rule_components: List[Dict]) -> Dict:
        """Check for OnetrustActiveGroups condition with value ',C0004,'"""
        condition_details = {
            "found": False,
            "value_match": False,
            "component_id": None,
            "component_name": None,
            "actual_value": None,
            "expected_value": ",C0004,"
        }
        
        for component in rule_components:
            attributes = component.get('attributes', {})
            delegate_id = attributes.get('delegate_descriptor_id', '')
            
            # Look for variable condition components
            if 'condition' in delegate_id.lower() and 'variable' in delegate_id.lower():
                settings = attributes.get('settings', {})
                
                # Parse settings if it's a string
                if isinstance(settings, str):
                    try:
                        settings = json.loads(settings)
                    except:
                        continue
                
                # Check for OnetrustActiveGroups variable condition
                if isinstance(settings, dict):
                    variable_name = settings.get('name', '').lower()
                    
                    if 'onetrustactivegroups' in variable_name:
                        condition_details["found"] = True
                        condition_details["component_id"] = component.get('id')
                        condition_details["component_name"] = attributes.get('name', 'Unnamed')
                        
                        # Check the value in variableValues array
                        variable_values = settings.get('variableValues', [])
                        if variable_values and len(variable_values) > 0:
                            value = variable_values[0].get('value', '')
                            condition_details["actual_value"] = value
                            
                            if value == ",C0004,":
                                condition_details["value_match"] = True
                        
                        # Also check legacy formats
                        if not condition_details["actual_value"]:
                            value = settings.get('rightOperand', settings.get('value', ''))
                            condition_details["actual_value"] = value
                            
                            if value == ",C0004,":
                                condition_details["value_match"] = True
                        
                        break
        
        return condition_details
    
    def _check_cookie_opt_out_condition(self, rule_components: List[Dict]) -> Dict:
        """Check for Cookie condition for 'ID' with value 'OPT_OUT'"""
        condition_details = {
            "found": False,
            "value_match": False,
            "component_id": None,
            "component_name": None,
            "actual_value": None,
            "expected_value": "OPT_OUT"
        }
        
        for component in rule_components:
            attributes = component.get('attributes', {})
            delegate_id = attributes.get('delegate_descriptor_id', '')
            
            # Look for cookie condition components
            if 'cookie' in delegate_id.lower() and 'condition' in delegate_id.lower():
                settings = attributes.get('settings', {})
                
                # Parse settings if it's a string
                if isinstance(settings, str):
                    try:
                        settings = json.loads(settings)
                    except:
                        continue
                
                # Check for Cookie 'ID' condition
                if isinstance(settings, dict):
                    cookie_name = settings.get('name', settings.get('cookieName', ''))
                    
                    if cookie_name == 'ID':
                        condition_details["found"] = True
                        condition_details["component_id"] = component.get('id')
                        condition_details["component_name"] = attributes.get('name', 'Unnamed')
                        
                        # Check the value in cookieValues array
                        cookie_values = settings.get('cookieValues', [])
                        if cookie_values and len(cookie_values) > 0:
                            value = cookie_values[0].get('value', '')
                            condition_details["actual_value"] = value
                            
                            if value == "OPT_OUT":
                                condition_details["value_match"] = True
                        
                        # Also check legacy formats
                        if not condition_details["actual_value"]:
                            value = settings.get('value', settings.get('rightOperand', ''))
                            condition_details["actual_value"] = value
                            
                            if value == "OPT_OUT":
                                condition_details["value_match"] = True
                        
                        break
        
        return condition_details
    
    def print_property_summary(self, properties: List[Dict]):
        """Print a summary of all properties"""
        print("\n📊 Property Summary:")
        print("-" * 80)
        
        for prop in properties:
            attrs = prop.get('attributes', {})
            print(f"ID: {prop.get('id', 'N/A')}")
            print(f"Name: {attrs.get('name', 'N/A')}")
            print(f"Platform: {attrs.get('platform', 'N/A')}")
            print(f"Status: {attrs.get('status', 'N/A')}")
            print(f"Created: {attrs.get('created_at', 'N/A')}")
            print("-" * 40)


def find_southwest_property_id(properties: List[Dict]) -> Optional[str]:
    """Find the Southwest.com and swabiz property ID"""
    for prop in properties:
        name = prop.get('attributes', {}).get('name', '').lower()
        if 'southwest .com and swabiz' in name or 'southwest.com and swabiz' in name:
            return prop.get('id')
    return None


def find_mobile_web_property_id(properties: List[Dict]) -> Optional[str]:
    """Find the Southwest Mobile Web property ID"""
    for prop in properties:
        name = prop.get('attributes', {}).get('name', '').lower()
        if 'southwest mobile web' in name:
            return prop.get('id')
    return None


def main():
    """Main function to run the data_a audit"""
    # Get the parent directory path for the credentials file
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    credentials_file = os.path.join(parent_dir, "config", "adobe-api-credentials.json")
    
    try:
        # Initialize client
        print("🚀 Initializing Adobe Launch API client for data_a audit...")
        client = AdobeLaunchClient(credentials_file)
        
        # Test connection
        if not client.test_connection():
            sys.exit(1)
        
        # Get all properties
        print("\n📋 Retrieving properties...")
        properties = client.get_properties()
        
        if not properties:
            print("No properties found or error retrieving properties")
            sys.exit(1)
        
        # Initialize auditor
        auditor = DataAAuditor(client)
        
        # Ask user what type of audit to perform
        print("\n🔍 Select data_a audit scope:")
        print("1. Audit specific Southwest.com and swabiz property only")
        print("2. Audit ALL properties for data_a references")
        print("3. Show property list and exit")
        
        choice = input("Enter your choice (1, 2, or 3): ").strip()
        
        if choice == '1':
            # Find Southwest.com and swabiz property
            southwest_property_id = find_southwest_property_id(properties)
            
            if southwest_property_id:
                print(f"\n🎯 Found Southwest.com and swabiz property: {southwest_property_id}")
                
                # Search for data_a references
                data_a_results = auditor.find_data_a_references(southwest_property_id)
                
                # Save results to outputs/audit_results folder
                results_dir = os.path.join(parent_dir, "outputs", "audit_results")
                os.makedirs(results_dir, exist_ok=True)
                output_file = os.path.join(results_dir, f"data_a_search_results_{southwest_property_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
                with open(output_file, 'w') as f:
                    json.dump(data_a_results, f, indent=2)
                
                print(f"\n✅ Search complete! Results saved to: {output_file}")
                
                # Print summary
                total_refs = data_a_results["references_found"]["total_count"]
                if total_refs > 0:
                    print(f"🚨 FOUND {total_refs} references to 'data_a' variable!")
                    print(f"   - Data Elements: {len(data_a_results['references_found']['data_elements'])}")
                    print(f"   - Rules: {len(data_a_results['references_found']['rules'])}")
                    print(f"   - Rule Components (Actions/Conditions/Events): {len(data_a_results['references_found']['rule_components'])}")
                    print(f"   - Extensions: {len(data_a_results['references_found']['extensions'])}")
                    print(f"\n📋 Check the JSON report for detailed information about each reference.")
                else:
                    print("✅ No references to 'data_a' found in this property.")
            else:
                print("❌ Could not find Southwest.com and swabiz property")
                print("\n📋 Available properties:")
                auditor.print_property_summary(properties)
        
        elif choice == '2':
            print("\n🌍 Starting comprehensive data_a audit across ALL properties...")
            
            # Audit all properties
            all_results = auditor.audit_all_properties_for_data_a(properties)
            
            # Save results to outputs/audit_results folder
            results_dir = os.path.join(parent_dir, "outputs", "audit_results")
            os.makedirs(results_dir, exist_ok=True)
            output_file = os.path.join(results_dir, f"data_a_comprehensive_audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json")
            with open(output_file, 'w') as f:
                json.dump(all_results, f, indent=2)
            
            print(f"\n✅ Comprehensive audit complete! Results saved to: {output_file}")
            
            # Print summary
            print(f"\n🚨 COMPREHENSIVE DATA_A AUDIT RESULTS:")
            print(f"   Total properties audited: {all_results['total_properties']}")
            print(f"   Properties with data_a references: {all_results['properties_with_data_a']}")
            print(f"   Total data_a references found: {all_results['total_references_found']}")
            
            if all_results['properties_with_data_a'] > 0:
                print(f"\n📋 Properties containing data_a:")
                for prop_result in all_results['property_results']:
                    if prop_result.get("references_found", {}).get("total_count", 0) > 0:
                        refs = prop_result['references_found']
                        print(f"   - {prop_result['property_name']}: {refs['total_count']} total references")
                        print(f"     └ Data Elements: {len(refs['data_elements'])}, Rules: {len(refs['rules'])}, Rule Components: {len(refs['rule_components'])}, Extensions: {len(refs['extensions'])}")
        
        elif choice == '3':
            print("\n📋 Available properties:")
            auditor.print_property_summary(properties)
        
        else:
            print("❌ Invalid choice. Please select 1, 2, or 3.")
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
