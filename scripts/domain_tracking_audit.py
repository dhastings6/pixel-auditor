#!/usr/bin/env python3
"""
Domain-Based Tracking Audit Script

This script audits Adobe Launch properties to identify all rules that contain
references to known tracking and advertising domains. This provides a comprehensive
view of all tracking pixels and third-party integrations, regardless of rule naming.

The script searches through:
- Rule component settings (actions, conditions, events)
- Custom JavaScript code within rules
- Extension configurations
- Data element definitions

Usage: python domain_tracking_audit.py
"""

import json
import sys
import os
import re
from datetime import datetime
from typing import Dict, List, Set, Optional

# Add the parent directory to the path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from audit_scripts.data_a_audit import AdobeLaunchClient, PropertyAuditor

# Comprehensive list of tracking and advertising domains
TRACKING_DOMAINS = [
    # Social Media Tracking
    "connect.facebook.net",
    "facebook.com",
    "tag.linkedin.com",
    "px.ads.linkedin.com",
    "ads-twitter.com",
    "ct.pinterest.com",
    "log.pinterest.com",
    "s.pinimg.com",
    "tr.snapchat.com",
    "sc-static.net",
    "analytics.tiktok.com",
    "business-api.tiktok.com",
    "events.redditmedia.com",
    "redditstatic.com",
    "a.quora.com",
    "q.quora.com",
    
    # Google Ecosystem
    "googletagmanager.com",
    "google-analytics.com",
    "googletagservices.com",
    "doubleclick.net",
    "googleadservices.com",
    "googlesyndication.com",
    "gstatic.com",
    
    # Microsoft/Bing
    "bat.bing.com",
    "clarity.ms",
    
    # Viewability & Brand Safety
    "moatads.com",
    "moatpixel.com",
    "adsafeprotected.com",
    "doubleverify.com",
    "tps.doubleverify.com",
    "pub.doubleverify.com",
    "imrworldwide.com",
    "scorecardresearch.com",
    "quantserve.com",
    
    # Data Management Platforms (DMPs)
    "crwdcntrl.net",
    "bluekai.com",
    "bkrtx.com",
    
    # Demand Side Platforms (DSPs)
    "adsrvr.org",
    "match.adsrvr.org",
    "insight.adsrvr.org",
    "adnxs.com",
    "adnxs-simple.com",
    "ib.adnxs.com",
    "mathtag.com",
    "criteo.com",
    "criteo.net",
    "bidr.io",
    
    # Supply Side Platforms (SSPs)
    "openx.net",
    "pubmatic.com",
    "rubiconproject.com",
    "magnite.com",
    "casalemedia.com",
    "indexww.com",
    
    # Content & Native Advertising
    "taboola.com",
    "trc.taboola.com",
    "outbrain.com",
    "tr.outbrain.com",
    
    # Ad Servers
    "advertising.com",
    "adtech.de",
    "serving-sys.com",
    "bs.serving-sys.com",
    "flashtalking.com",
    "servedby.flashtalking.com",
    "adform.net",
    
    # Identity & Data
    "rfihub.com",
    "tapad.com",
    "rlcdn.com",
    "id5-sync.com",
    "liveintent.com",
    "liadm.com",
    
    # Amazon Advertising
    "amazon-adsystem.com",
    "aax.amazon-adsystem.com",
    "mads.amazon-adsystem.com",
    
    # Analytics & Customer Data Platforms
    "cdn.segment.com",
    "api.segment.io",
    "mixpanel.com",
    "api.mixpanel.com",
    "cdn.mxpnl.com",
    "heapanalytics.com",
    "cdn.heapanalytics.com",
    "tealiumiq.com",
    "collect.tealiumiq.com",
    "tags.tiqcdn.com",
    
    # A/B Testing & Optimization
    "optimizely.com",
    "cdn.optimizely.com",
    "logx.optimizely.com",
    "visualwebsiteoptimizer.com",
    "vwo.com",
    "dev.visualwebsiteoptimizer.com",
    
    # User Experience & Heatmaps
    "hotjar.com",
    "static.hotjar.com",
    "in.hotjar.com",
    "fullstory.com",
    "edge.fullstory.com",
    "mouseflow.com",
    "luckyorange.com",
    "crazyegg.com",
    "script.crazyegg.com",
    "contentsquare.net",
    "quantummetric.com",
    
    # Marketing Automation
    "hubspot.com",
    "hs-analytics.net",
    "hs-scripts.com",
    "marketo.com",
    "munchkin.marketo.net",
    "pardot.com",
    "pi.pardot.com",
    "klaviyo.com",
    "static.klaviyo.com",
    "customer.io",
    "track.customer.io",
    "iterable.com",
    "js.iterable.com",
    
    # Affiliate Marketing
    "impact.com",
    "pixel.impactradius.com",
    "rakutenmarketing.com",
    "linksynergy.com",
    "track.linksynergy.com",
    "cj.com",
    "emjcd.com",
    "shareasale.com",
    "awin.com",
    "awin1.com",
    "dwin1.com",
    "partnerize.com",
    "t.partnerize.com",
    "pepperjamnetwork.com",
    "avantlink.com",
    "hasoffers.com",
    "go2cloud.org",
    "skimresources.com",
    "px.skimlinks.com",
    
    # International
    "mc.yandex.ru",
    "hm.baidu.com"
]


class DomainTrackingAuditor:
    """Auditor for finding tracking domain references in Adobe Launch properties"""
    
    def __init__(self, client: AdobeLaunchClient):
        self.client = client
        self.tracking_domains = set(TRACKING_DOMAINS)
    
    def audit_property_for_tracking_domains(self, property_id: str) -> Dict:
        """Audit a property for all tracking domain references"""
        print(f"\n🔍 Auditing property for tracking domains: {property_id}")
        
        # Get property details
        property_details = self.client.get_property_details(property_id)
        if not property_details:
            return {"error": "Could not retrieve property details"}
        
        property_name = property_details.get('attributes', {}).get('name', 'Unknown')
        print(f"📋 Property: {property_name}")
        
        # Initialize results
        audit_results = {
            "property_id": property_id,
            "property_name": property_name,
            "audit_timestamp": datetime.now().isoformat(),
            "domains_searched": len(self.tracking_domains),
            "tracking_domains_list": sorted(list(self.tracking_domains)),
            "results": {
                "rules_with_tracking": [],
                "data_elements_with_tracking": [],
                "extensions_with_tracking": [],
                "summary": {
                    "total_rules_scanned": 0,
                    "rules_with_tracking_domains": 0,
                    "total_data_elements_scanned": 0,
                    "data_elements_with_tracking_domains": 0,
                    "total_extensions_scanned": 0,
                    "extensions_with_tracking_domains": 0,
                    "unique_domains_found": set(),
                    "domain_frequency": {}
                }
            }
        }
        
        # Audit rules and their components
        print("🔍 Auditing rules and rule components...")
        rules = self.client.get_property_rules(property_id)
        audit_results["results"]["summary"]["total_rules_scanned"] = len(rules)
        
        for rule in rules:
            rule_tracking_info = self._audit_rule_for_domains(rule)
            if rule_tracking_info["domains_found"]:
                audit_results["results"]["rules_with_tracking"].append(rule_tracking_info)
                audit_results["results"]["summary"]["rules_with_tracking_domains"] += 1
                
                # Update domain frequency
                for domain in rule_tracking_info["domains_found"]:
                    audit_results["results"]["summary"]["unique_domains_found"].add(domain)
                    freq = audit_results["results"]["summary"]["domain_frequency"]
                    freq[domain] = freq.get(domain, 0) + 1
        
        # Audit data elements
        print("🔍 Auditing data elements...")
        data_elements = self.client.get_property_data_elements(property_id)
        audit_results["results"]["summary"]["total_data_elements_scanned"] = len(data_elements)
        
        for data_element in data_elements:
            de_tracking_info = self._audit_data_element_for_domains(data_element)
            if de_tracking_info["domains_found"]:
                audit_results["results"]["data_elements_with_tracking"].append(de_tracking_info)
                audit_results["results"]["summary"]["data_elements_with_tracking_domains"] += 1
                
                # Update domain frequency
                for domain in de_tracking_info["domains_found"]:
                    audit_results["results"]["summary"]["unique_domains_found"].add(domain)
                    freq = audit_results["results"]["summary"]["domain_frequency"]
                    freq[domain] = freq.get(domain, 0) + 1
        
        # Audit extensions
        print("🔍 Auditing extensions...")
        extensions = self.client.get_property_extensions(property_id)
        audit_results["results"]["summary"]["total_extensions_scanned"] = len(extensions)
        
        for extension in extensions:
            ext_tracking_info = self._audit_extension_for_domains(extension)
            if ext_tracking_info["domains_found"]:
                audit_results["results"]["extensions_with_tracking"].append(ext_tracking_info)
                audit_results["results"]["summary"]["extensions_with_tracking_domains"] += 1
                
                # Update domain frequency
                for domain in ext_tracking_info["domains_found"]:
                    audit_results["results"]["summary"]["unique_domains_found"].add(domain)
                    freq = audit_results["results"]["summary"]["domain_frequency"]
                    freq[domain] = freq.get(domain, 0) + 1
        
        # Convert set to list for JSON serialization
        audit_results["results"]["summary"]["unique_domains_found"] = sorted(list(audit_results["results"]["summary"]["unique_domains_found"]))
        
        return audit_results
    
    def _audit_rule_for_domains(self, rule: Dict) -> Dict:
        """Audit a single rule and its components for tracking domains"""
        rule_id = rule.get('id')
        rule_name = rule.get('attributes', {}).get('name', 'Unnamed')
        
        rule_info = {
            "rule_id": rule_id,
            "rule_name": rule_name,
            "domains_found": set(),
            "component_details": []
        }
        
        # Get rule components
        rule_components = self.client.get_rule_components(rule_id)
        
        for component in rule_components:
            component_domains = self._search_component_for_domains(component)
            if component_domains:
                rule_info["domains_found"].update(component_domains)
                
                component_info = {
                    "component_id": component.get('id'),
                    "component_type": self._get_component_type(component),
                    "delegate_descriptor_id": component.get('attributes', {}).get('delegate_descriptor_id', 'N/A'),
                    "domains_found": list(component_domains),
                    "contexts": self._get_domain_contexts(component, component_domains)
                }
                rule_info["component_details"].append(component_info)
        
        # Convert set to list for JSON serialization
        rule_info["domains_found"] = list(rule_info["domains_found"])
        
        return rule_info
    
    def _audit_data_element_for_domains(self, data_element: Dict) -> Dict:
        """Audit a single data element for tracking domains"""
        de_id = data_element.get('id')
        de_name = data_element.get('attributes', {}).get('name', 'Unnamed')
        
        de_info = {
            "data_element_id": de_id,
            "data_element_name": de_name,
            "domains_found": set(),
            "contexts": []
        }
        
        # Search in data element settings
        domains = self._search_component_for_domains(data_element)
        if domains:
            de_info["domains_found"].update(domains)
            de_info["contexts"] = self._get_domain_contexts(data_element, domains)
        
        # Convert set to list for JSON serialization
        de_info["domains_found"] = list(de_info["domains_found"])
        
        return de_info
    
    def _audit_extension_for_domains(self, extension: Dict) -> Dict:
        """Audit a single extension for tracking domains"""
        ext_id = extension.get('id')
        ext_name = extension.get('attributes', {}).get('display_name', 'Unnamed')
        
        ext_info = {
            "extension_id": ext_id,
            "extension_name": ext_name,
            "domains_found": set(),
            "contexts": []
        }
        
        # Search in extension settings
        domains = self._search_component_for_domains(extension)
        if domains:
            ext_info["domains_found"].update(domains)
            ext_info["contexts"] = self._get_domain_contexts(extension, domains)
        
        # Convert set to list for JSON serialization
        ext_info["domains_found"] = list(ext_info["domains_found"])
        
        return ext_info
    
    def _search_component_for_domains(self, component: Dict) -> Set[str]:
        """Search a component for tracking domain references"""
        found_domains = set()
        
        # Convert component to string for searching
        component_str = json.dumps(component, indent=2).lower()
        
        # Search for each tracking domain
        for domain in self.tracking_domains:
            # Create various search patterns for the domain
            patterns = [
                domain.lower(),
                f"https://{domain.lower()}",
                f"http://{domain.lower()}",
                f"//:{domain.lower()}",
                f"'{domain.lower()}'",
                f'"{domain.lower()}"',
                f"/{domain.lower()}/",
                f".{domain.lower()}",
                domain.lower().replace(".", r"\."),  # Escaped dots
            ]
            
            for pattern in patterns:
                if pattern in component_str:
                    found_domains.add(domain)
                    break  # Found this domain, move to next
        
        return found_domains
    
    def _get_component_type(self, component: Dict) -> str:
        """Determine the type of rule component"""
        delegate_id = component.get('attributes', {}).get('delegate_descriptor_id', '').lower()
        
        if 'action' in delegate_id:
            return "action"
        elif 'condition' in delegate_id:
            return "condition"
        elif 'event' in delegate_id:
            return "event"
        else:
            return "unknown"
    
    def _get_domain_contexts(self, component: Dict, domains: Set[str]) -> List[Dict]:
        """Get context information for where domains were found"""
        contexts = []
        component_str = json.dumps(component, indent=2)
        
        for domain in domains:
            # Find context around domain occurrences
            domain_contexts = []
            
            # Search for domain in different formats
            patterns = [domain, f"https://{domain}", f"http://{domain}"]
            
            for pattern in patterns:
                start_idx = 0
                while True:
                    idx = component_str.lower().find(pattern.lower(), start_idx)
                    if idx == -1:
                        break
                    
                    # Extract context around the match
                    context_start = max(0, idx - 100)
                    context_end = min(len(component_str), idx + len(pattern) + 100)
                    context = component_str[context_start:context_end].strip()
                    
                    if context not in domain_contexts:
                        domain_contexts.append(context)
                    
                    start_idx = idx + 1
            
            if domain_contexts:
                contexts.append({
                    "domain": domain,
                    "occurrences": len(domain_contexts),
                    "contexts": domain_contexts[:3]  # Limit to first 3 contexts
                })
        
        return contexts


def main():
    """Main function to run the domain tracking audit"""
    # Get the parent directory path for the credentials file
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    credentials_file = os.path.join(parent_dir, "adobe-api-credentials.json")
    
    try:
        # Initialize client
        print("🚀 Initializing Adobe Launch API client for Domain Tracking Audit...")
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
        auditor = DomainTrackingAuditor(client)
        
        print(f"\n🎯 Tracking Domain Audit - Searching for {len(TRACKING_DOMAINS)} known tracking domains")
        
        # Display available properties for selection
        print("\n📋 Available Properties for Domain Tracking Audit:")
        print("-" * 80)
        for i, prop in enumerate(properties, 1):
            attrs = prop.get('attributes', {})
            name = attrs.get('name', 'Unknown')
            prop_id = prop.get('id', 'Unknown')
            platform = attrs.get('platform', 'N/A')
            status = attrs.get('status', 'N/A')
            print(f"{i:2d}. {name}")
            print(f"    ID: {prop_id}")
            print(f"    Platform: {platform} | Status: {status}")
            print("-" * 40)
        
        # Get user selection
        while True:
            try:
                choice = input(f"\nSelect a property to audit (1-{len(properties)}): ").strip()
                
                if not choice:
                    print("❌ Please enter a number.")
                    continue
                
                choice_num = int(choice)
                
                if 1 <= choice_num <= len(properties):
                    selected_property = properties[choice_num - 1]
                    break
                else:
                    print(f"❌ Please enter a number between 1 and {len(properties)}.")
                    continue
                    
            except ValueError:
                print("❌ Please enter a valid number.")
                continue
            except KeyboardInterrupt:
                print("\n\n❌ Audit cancelled by user.")
                sys.exit(0)
        
        # Get selected property details
        selected_property_id = selected_property.get('id')
        selected_property_name = selected_property.get('attributes', {}).get('name', 'Unknown')
        
        print(f"\n🎯 Selected property: {selected_property_name}")
        print(f"🔑 Property ID: {selected_property_id}")
        print(f"🔍 Searching for {len(TRACKING_DOMAINS)} tracking domains...")
        
        # Perform domain tracking audit
        domain_audit_results = auditor.audit_property_for_tracking_domains(selected_property_id)
        
        # Save results to audit_results folder
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        results_dir = os.path.join(parent_dir, "audit_results")
        os.makedirs(results_dir, exist_ok=True)
        output_file = os.path.join(results_dir, f"domain_tracking_audit_{selected_property_id}_{timestamp}.json")
        
        with open(output_file, 'w') as f:
            json.dump(domain_audit_results, f, indent=2)
        
        print(f"\n✅ Domain tracking audit complete! Results saved to: {output_file}")
        
        # Print summary
        summary = domain_audit_results["results"]["summary"]
        
        print(f"\n🚨 DOMAIN TRACKING AUDIT RESULTS:")
        print(f"   Property: {selected_property_name}")
        print(f"   Domains searched: {domain_audit_results['domains_searched']}")
        print(f"   Rules scanned: {summary['total_rules_scanned']}")
        print(f"   Rules with tracking domains: {summary['rules_with_tracking_domains']}")
        print(f"   Data elements scanned: {summary['total_data_elements_scanned']}")
        print(f"   Data elements with tracking domains: {summary['data_elements_with_tracking_domains']}")
        print(f"   Extensions scanned: {summary['total_extensions_scanned']}")
        print(f"   Extensions with tracking domains: {summary['extensions_with_tracking_domains']}")
        print(f"   Unique tracking domains found: {len(summary['unique_domains_found'])}")
        
        if summary['unique_domains_found']:
            print(f"\n🔍 TRACKING DOMAINS FOUND:")
            for domain in summary['unique_domains_found']:
                frequency = summary['domain_frequency'].get(domain, 0)
                print(f"   - {domain} (found in {frequency} component{'s' if frequency != 1 else ''})")
        
        print(f"\n📄 Detailed audit results have been saved to: {output_file}")
        
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
