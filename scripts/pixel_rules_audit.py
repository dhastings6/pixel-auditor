#!/usr/bin/env python3
"""
Enhanced Tracking Rules Compliance Audit Script

This script audits Adobe Launch properties to identify rules containing tracking domains
and checks them for compliance with privacy conditions:
1. OnetrustActiveGroups condition with value ',C0004,'
2. Cookie condition for 'ID' with value 'OPT_OUT'

Uses domain-based detection to identify tracking rules rather than relying on rule names.
Searches for 134+ known tracking and advertising domains across all rule components.

Usage: python pixel_rules_audit.py
"""

import json
import sys
import os
from datetime import datetime
from typing import Dict, List, Set

# Add the parent directory to the path to import modules
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from scripts.data_a_audit import AdobeLaunchClient, PropertyAuditor

# Comprehensive list of tracking and advertising domains
TRACKING_DOMAINS = [
    # Social Media Tracking
    "connect.facebook.net", "facebook.com", "tag.linkedin.com", "px.ads.linkedin.com",
    "ads-twitter.com", "ct.pinterest.com", "log.pinterest.com", "s.pinimg.com",
    "tr.snapchat.com", "sc-static.net", "analytics.tiktok.com", "business-api.tiktok.com",
    "events.redditmedia.com", "redditstatic.com", "a.quora.com", "q.quora.com",
    
    # Google Ecosystem
    "googletagmanager.com", "google-analytics.com", "googletagservices.com", "doubleclick.net",
    "googleadservices.com", "googlesyndication.com", "gstatic.com",
    
    # Microsoft/Bing
    "bat.bing.com", "clarity.ms",
    
    # Viewability & Brand Safety
    "moatads.com", "moatpixel.com", "adsafeprotected.com", "doubleverify.com",
    "tps.doubleverify.com", "pub.doubleverify.com", "imrworldwide.com",
    "scorecardresearch.com", "quantserve.com",
    
    # Data Management Platforms (DMPs)
    "crwdcntrl.net", "bluekai.com", "bkrtx.com",
    
    # Demand Side Platforms (DSPs)
    "adsrvr.org", "match.adsrvr.org", "insight.adsrvr.org", "adnxs.com",
    "adnxs-simple.com", "ib.adnxs.com", "mathtag.com", "criteo.com", "criteo.net", "bidr.io",
    
    # Supply Side Platforms (SSPs)
    "openx.net", "pubmatic.com", "rubiconproject.com", "magnite.com",
    "casalemedia.com", "indexww.com",
    
    # Content & Native Advertising
    "taboola.com", "trc.taboola.com", "outbrain.com", "tr.outbrain.com",
    
    # Ad Servers
    "advertising.com", "adtech.de", "serving-sys.com", "bs.serving-sys.com",
    "flashtalking.com", "servedby.flashtalking.com", "adform.net",
    
    # Identity & Data
    "rfihub.com", "tapad.com", "rlcdn.com", "id5-sync.com", "liveintent.com", "liadm.com",
    
    # Amazon Advertising
    "amazon-adsystem.com", "aax.amazon-adsystem.com", "mads.amazon-adsystem.com",
    
    # Analytics & Customer Data Platforms
    "cdn.segment.com", "api.segment.io", "mixpanel.com", "api.mixpanel.com", "cdn.mxpnl.com",
    "heapanalytics.com", "cdn.heapanalytics.com", "tealiumiq.com", "collect.tealiumiq.com",
    "tags.tiqcdn.com",
    
    # A/B Testing & Optimization
    "optimizely.com", "cdn.optimizely.com", "logx.optimizely.com", "visualwebsiteoptimizer.com",
    "vwo.com", "dev.visualwebsiteoptimizer.com",
    
    # User Experience & Heatmaps
    "hotjar.com", "static.hotjar.com", "in.hotjar.com", "fullstory.com", "edge.fullstory.com",
    "mouseflow.com", "luckyorange.com", "crazyegg.com", "script.crazyegg.com",
    "contentsquare.net", "quantummetric.com",
    
    # Marketing Automation
    "hubspot.com", "hs-analytics.net", "hs-scripts.com", "marketo.com", "munchkin.marketo.net",
    "pardot.com", "pi.pardot.com", "klaviyo.com", "static.klaviyo.com", "customer.io",
    "track.customer.io", "iterable.com", "js.iterable.com",
    
    # Affiliate Marketing
    "impact.com", "pixel.impactradius.com", "rakutenmarketing.com", "linksynergy.com",
    "track.linksynergy.com", "cj.com", "emjcd.com", "shareasale.com", "awin.com",
    "awin1.com", "dwin1.com", "partnerize.com", "t.partnerize.com", "pepperjamnetwork.com",
    "avantlink.com", "hasoffers.com", "go2cloud.org", "skimresources.com", "px.skimlinks.com",
    
    # International
    "mc.yandex.ru", "hm.baidu.com"
]


class EnhancedPropertyAuditor(PropertyAuditor):
    """Enhanced property auditor that uses domain-based detection for tracking rules"""
    
    def __init__(self, client: AdobeLaunchClient):
        super().__init__(client)
        self.tracking_domains = set(TRACKING_DOMAINS)
    
    def audit_tracking_rules_compliance(self, property_id: str) -> Dict:
        """Audit rules containing tracking domains for compliance conditions"""
        print(f"\n🔍 Auditing tracking rules compliance in property: {property_id}")
        
        # Get property details
        property_details = self.client.get_property_details(property_id)
        if not property_details:
            return {"error": "Could not retrieve property details"}
        
        property_name = property_details.get('attributes', {}).get('name', 'Unknown')
        print(f"📋 Property: {property_name}")
        print(f"🎯 Searching for rules containing {len(self.tracking_domains)} tracking domains...")
        
        # Get all rules
        print("🔍 Retrieving all rules...")
        rules = self.client.get_property_rules(property_id)
        
        # Find rules with tracking domains
        tracking_rules = []
        print("🔍 Scanning rules for tracking domains...")
        
        for i, rule in enumerate(rules, 1):
            if i % 50 == 0:  # Progress indicator
                print(f"  📊 Progress: {i}/{len(rules)} rules scanned...")
            
            rule_domains = self._get_rule_tracking_domains(rule)
            if rule_domains:
                tracking_rules.append({
                    "rule": rule,
                    "domains_found": list(rule_domains)
                })
        
        print(f"📊 Found {len(tracking_rules)} rules with tracking domains out of {len(rules)} total rules")
        
        # Initialize results
        audit_results = {
            "property_id": property_id,
            "property_name": property_name,
            "audit_timestamp": datetime.now().isoformat(),
            "detection_method": "domain-based",
            "domains_searched": len(self.tracking_domains),
            "total_rules": len(rules),
            "tracking_rules_count": len(tracking_rules),
            "audit_results": [],
            "summary": {
                "total_with_both_conditions": 0,
                "total_with_onetrust_condition": 0,
                "total_with_cookie_condition": 0,
                "unique_domains_found": set(),
                "domain_frequency": {}
            }
        }
        
        # Audit each tracking rule for compliance
        print("🔍 Checking tracking rules for privacy compliance conditions...")
        
        for i, tracking_rule_info in enumerate(tracking_rules, 1):
            rule = tracking_rule_info["rule"]
            domains_found = tracking_rule_info["domains_found"]
            
            rule_id = rule.get('id')
            rule_name = rule.get('attributes', {}).get('name', 'Unnamed')
            
            print(f"  📋 [{i}/{len(tracking_rules)}] Auditing rule: {rule_name}")
            
            # Get rule components for compliance checking
            rule_components = self.client.get_rule_components(rule_id)
            
            # Check for required conditions
            onetrust_condition = self._check_onetrust_condition(rule_components)
            cookie_condition = self._check_cookie_opt_out_condition(rule_components)
            
            both_conditions = (onetrust_condition["found"] and onetrust_condition["value_match"] and
                             cookie_condition["found"] and cookie_condition["value_match"])
            
            # Build result for this rule
            rule_result = {
                "rule_id": rule_id,
                "rule_name": rule_name,
                "tracking_domains_found": domains_found,
                "has_onetrust_condition": onetrust_condition["found"],
                "onetrust_value_match": onetrust_condition["value_match"],
                "has_cookie_opt_out_condition": cookie_condition["found"],
                "cookie_value_match": cookie_condition["value_match"],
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
            
            # Update domain frequency
            for domain in domains_found:
                audit_results["summary"]["unique_domains_found"].add(domain)
                freq = audit_results["summary"]["domain_frequency"]
                freq[domain] = freq.get(domain, 0) + 1
        
        # Convert set to list for JSON serialization
        audit_results["summary"]["unique_domains_found"] = sorted(list(audit_results["summary"]["unique_domains_found"]))
        
        return audit_results
    
    def _get_rule_tracking_domains(self, rule: Dict) -> Set[str]:
        """Get tracking domains found in a rule and its components"""
        found_domains = set()
        rule_id = rule.get('id')
        
        # Get rule components
        rule_components = self.client.get_rule_components(rule_id)
        
        # Search each component for tracking domains
        for component in rule_components:
            component_domains = self._search_component_for_domains(component)
            found_domains.update(component_domains)
        
        return found_domains
    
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
            ]
            
            for pattern in patterns:
                if pattern in component_str:
                    found_domains.add(domain)
                    break  # Found this domain, move to next
        
        return found_domains


def main():
    """Main function to audit pixel rules"""
    # Get the parent directory path for the credentials file
    parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    credentials_file = os.path.join(parent_dir, "config", "adobe-api-credentials.json")
    
    try:
        # Initialize client
        print("🚀 Initializing Adobe Launch API client for Pixel Rules Audit...")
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
        
        # Initialize enhanced auditor
        auditor = EnhancedPropertyAuditor(client)
        
        # Display available properties for selection
        print("\n📋 Available Properties for Pixel Rules Audit:")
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
        print(f"\n🔍 Auditing tracking rules for privacy compliance...")
        print(f"🎯 Using domain-based detection for {len(TRACKING_DOMAINS)} tracking domains")
        
        # Audit tracking rules for compliance conditions
        pixel_audit_results = auditor.audit_tracking_rules_compliance(selected_property_id)
        
        # Save results to outputs/audit_results folder
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        results_dir = os.path.join(parent_dir, "outputs", "audit_results")
        output_file = os.path.join(results_dir, f"pixel_rules_audit_{selected_property_id}_{timestamp}.json")
        with open(output_file, 'w') as f:
            json.dump(pixel_audit_results, f, indent=2)
        
        print(f"\n✅ Pixel rules audit complete! Results saved to: {output_file}")
        
        # Print detailed summary
        summary = pixel_audit_results.get("summary", {})
        total_tracking_rules = pixel_audit_results.get('tracking_rules_count', 0)
        unique_domains = summary.get('unique_domains_found', [])
        
        print(f"\n🚨 TRACKING RULES COMPLIANCE AUDIT RESULTS:")
        print(f"   Property: {selected_property_name}")
        print(f"   Detection method: Domain-based")
        print(f"   Total rules scanned: {pixel_audit_results.get('total_rules', 0)}")
        print(f"   Rules with tracking domains found: {total_tracking_rules}")
        print(f"   Unique tracking domains detected: {len(unique_domains)}")
        print(f"   Rules with OnetrustActiveGroups condition: {summary.get('total_with_onetrust_condition', 0)}")
        print(f"   Rules with Cookie OPT_OUT condition: {summary.get('total_with_cookie_condition', 0)}")
        print(f"   Rules with BOTH conditions (compliant): {summary.get('total_with_both_conditions', 0)}")
        
        if unique_domains:
            print(f"\n🔍 TRACKING DOMAINS DETECTED:")
            domain_freq = summary.get('domain_frequency', {})
            for domain in unique_domains[:10]:  # Show top 10
                freq = domain_freq.get(domain, 0)
                print(f"   - {domain} (found in {freq} rule{'s' if freq != 1 else ''})")
            if len(unique_domains) > 10:
                print(f"   ... and {len(unique_domains) - 10} more domains")
        
        # Show rules missing conditions
        missing_conditions = []
        for result in pixel_audit_results.get("audit_results", []):
            if not result["both_conditions_present"]:
                missing_info = {
                    "rule_name": result["rule_name"],
                    "rule_id": result["rule_id"],
                    "tracking_domains": result.get("tracking_domains_found", []),
                    "missing_onetrust": not result["has_onetrust_condition"],
                    "missing_cookie": not result["has_cookie_opt_out_condition"],
                    "onetrust_value_match": result.get("onetrust_value_match", False),
                    "cookie_value_match": result.get("cookie_value_match", False)
                }
                missing_conditions.append(missing_info)
        
        if missing_conditions:
            print(f"\n⚠️  NON-COMPLIANT TRACKING RULES ({len(missing_conditions)} rules):")
            for rule in missing_conditions:
                print(f"\n   📋 Rule: {rule['rule_name']} (ID: {rule['rule_id']})")
                print(f"     🎯 Tracking domains: {', '.join(rule['tracking_domains'])}")
                
                if rule['missing_onetrust']:
                    print(f"     ❌ Missing OnetrustActiveGroups condition with value ',C0004,'")
                elif not rule['onetrust_value_match']:
                    print(f"     ⚠️  OnetrustActiveGroups condition found but value doesn't match ',C0004,'")
                else:
                    print(f"     ✅ OnetrustActiveGroups condition present and correct")
                
                if rule['missing_cookie']:
                    print(f"     ❌ Missing Cookie 'ID' condition with value 'OPT_OUT'")
                elif not rule['cookie_value_match']:
                    print(f"     ⚠️  Cookie 'ID' condition found but value doesn't match 'OPT_OUT'")
                else:
                    print(f"     ✅ Cookie 'ID' condition present and correct")
        else:
            print("\n✅ All tracking rules have both required conditions with correct values!")
        
        # Show rules with correct conditions
        correct_rules = [result for result in pixel_audit_results.get("audit_results", []) 
                       if result["both_conditions_present"]]
        
        if correct_rules:
            print(f"\n✅ COMPLIANT TRACKING RULES ({len(correct_rules)} rules):")
            for result in correct_rules:
                domains = result.get("tracking_domains_found", [])
                print(f"   - {result['rule_name']} (ID: {result['rule_id']})")
                print(f"     🎯 Domains: {', '.join(domains[:3])}{'...' if len(domains) > 3 else ''}")
        
        print(f"\n📄 Detailed audit results have been saved to: {output_file}")
    
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
