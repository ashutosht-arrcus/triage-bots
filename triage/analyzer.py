"""
Rule-based analyzer for interface command outputs.
Parses command outputs and identifies common issues without requiring external APIs.
"""

import re


class InterfaceAnalyzer:
    """Analyzes interface-related command outputs and identifies issues."""
    
    def __init__(self):
        self.findings = []
        self.parsed_data = {}
    
    def analyze_show_interface(self, output):
        """Parse and analyze 'show interface' output."""
        findings = []
        data = self._parse_show_interface(output)
        
        if not data:
            return ["Could not parse interface output"]
        
        # Check admin vs oper status
        enabled = data.get('enabled', '').lower()
        admin_status = data.get('admin-status', '').lower()
        oper_status = data.get('oper-status', '').lower()
        
        if enabled == 'false':
            findings.append("⚠️ Interface is administratively disabled (enabled: false)")
        
        if admin_status == 'down':
            findings.append("⚠️ Admin status is DOWN")
        
        if oper_status == 'down':
            if admin_status == 'up' or enabled == 'true':
                findings.append("🔴 Operational status is DOWN but interface is enabled (physical link issue)")
            else:
                findings.append("ℹ️ Operational status is DOWN (expected, interface is disabled)")
        
        # Check for errors
        error_types = [
            ('in-errors', 'Input errors'),
            ('out-errors', 'Output errors'),
            ('in-discards', 'Input discards'),
            ('out-discards', 'Output discards'),
            ('queue-drop-pkts', 'Queue drops'),
            ('errors fcs-error', 'FCS errors'),
            ('errors align-error', 'Alignment errors'),
            ('errors symbol-error', 'Symbol errors'),
        ]
        
        for field, label in error_types:
            value = data.get(field, 0)
            try:
                if int(value) > 0:
                    findings.append(f"⚠️ {label}: {value}")
            except (ValueError, TypeError):
                pass
        
        # Check FEC errors
        fec_corrected = data.get('fec-corrected-errors', 0)
        fec_uncorrected = data.get('fec-uncorrected-errors', 0)
        
        try:
            if int(fec_uncorrected) > 0:
                findings.append(f"🔴 FEC uncorrected errors: {fec_uncorrected} (potential signal quality issue)")
            elif int(fec_corrected) > 0:
                findings.append(f"⚠️ FEC corrected errors: {fec_corrected} (minor signal quality degradation)")
        except (ValueError, TypeError):
            pass
        
        # Check for traffic
        in_pkts = data.get('counters in-pkts', 0)
        out_pkts = data.get('counters out-pkts', 0)
        
        try:
            if int(in_pkts) == 0 and int(out_pkts) == 0:
                if oper_status == 'up':
                    findings.append("ℹ️ No traffic observed on interface")
        except (ValueError, TypeError):
            pass
        
        # Check speed configuration
        port_speed = data.get('ethernet state port-speed', '')
        if 'unknown' in port_speed.lower():
            findings.append("⚠️ Port speed is UNKNOWN (check physical connection or configuration)")
        
        # Store parsed data
        self.parsed_data['interface'] = data
        
        return findings if findings else ["✅ No obvious issues detected in interface output"]
    
    def _parse_show_interface(self, output):
        """Parse show interface output into a dictionary."""
        data = {}
        lines = output.strip().split('\n')
        
        for line in lines:
            line = line.strip()
            if not line or line.startswith('interface '):
                continue
            
            # Parse key-value pairs
            parts = line.split(None, 1)
            if len(parts) == 2:
                key, value = parts
                data[key] = value
            elif len(parts) > 2:
                # Handle nested keys like "counters in-octets"
                data[line] = True
        
        return data
    
    def analyze_lacp_output(self, output):
        """Analyze LACP interface output."""
        findings = []
        
        # Check for common LACP states
        if 'collecting' in output.lower() and 'distributing' in output.lower():
            findings.append("✅ LACP is in collecting/distributing state (active)")
        elif 'defaulted' in output.lower():
            findings.append("🔴 LACP in DEFAULTED state (not receiving partner PDUs)")
        elif 'expired' in output.lower():
            findings.append("⚠️ LACP in EXPIRED state (partner timeout)")
        
        # Check for actor/partner mismatch
        if 'actor' in output.lower() and 'partner' in output.lower():
            # This would need more sophisticated parsing
            findings.append("ℹ️ LACP actor and partner information present")
        
        return findings if findings else ["ℹ️ LACP output requires manual review"]
    
    def analyze_ip_link_output(self, output):
        """Analyze 'ip link show' output."""
        findings = []
        
        # Check link state
        if 'state DOWN' in output:
            findings.append("⚠️ Link state is DOWN")
        elif 'state UP' in output:
            findings.append("✅ Link state is UP")
        
        # Check for NO-CARRIER
        if 'NO-CARRIER' in output:
            findings.append("🔴 NO-CARRIER detected (physical link not established)")
        
        # Check for LOWER_UP
        if 'LOWER_UP' in output:
            findings.append("✅ Physical layer is UP")
        
        # Check master/slave relationships (for bonds)
        master_match = re.search(r'master (\S+)', output)
        if master_match:
            findings.append(f"ℹ️ Interface is enslaved to: {master_match.group(1)}")
        
        return findings if findings else ["ℹ️ IP link output requires manual review"]
    
    def analyze_all_outputs(self, outputs):
        """Analyze multiple command outputs and return comprehensive findings."""
        all_findings = {
            'summary': [],
            'interface_analysis': [],
            'lacp_analysis': [],
            'link_analysis': [],
            'other': []
        }
        
        for i, output in enumerate(outputs):
            output_lower = output.lower()
            
            # Determine output type and analyze accordingly
            if 'admin-status' in output_lower or 'oper-status' in output_lower:
                findings = self.analyze_show_interface(output)
                all_findings['interface_analysis'].extend(findings)
            if 'lacp' in output_lower or 'actor' in output_lower:
                findings = self.analyze_lacp_output(output)
                all_findings['lacp_analysis'].extend(findings)
            if 'link/ether' in output_lower or 'state' in output_lower:
                findings = self.analyze_ip_link_output(output)
                all_findings['link_analysis'].extend(findings)
         
            all_findings['other'].append(f"Output {i+1}: Stored for manual review")
        
        # Generate summary
        critical_count = sum(1 for findings in all_findings.values() 
                           for f in findings if '🔴' in str(f))
        warning_count = sum(1 for findings in all_findings.values() 
                          for f in findings if '⚠️' in str(f))
        
        if critical_count > 0:
            all_findings['summary'].append(f"🔴 Found {critical_count} critical issue(s)")
        if warning_count > 0:
            all_findings['summary'].append(f"⚠️ Found {warning_count} warning(s)")
        if critical_count == 0 and warning_count == 0:
            all_findings['summary'].append("✅ No critical issues detected")
        
        return all_findings
    
    def format_findings(self, findings_dict):
        """Format findings into a readable string."""
        output = []
        
        if findings_dict.get('summary'):
            output.append("=== ANALYSIS SUMMARY ===")
            for finding in findings_dict['summary']:
                output.append(finding)
            output.append("")
        
        if findings_dict.get('interface_analysis'):
            output.append("=== Interface Analysis ===")
            for finding in findings_dict['interface_analysis']:
                output.append(f"  • {finding}")
            output.append("")
        
        if findings_dict.get('lacp_analysis'):
            output.append("=== LACP Analysis ===")
            for finding in findings_dict['lacp_analysis']:
                output.append(f"  • {finding}")
            output.append("")
        
        if findings_dict.get('link_analysis'):
            output.append("=== Link Analysis ===")
            for finding in findings_dict['link_analysis']:
                output.append(f"  • {finding}")
            output.append("")
        
        return "\n".join(output)
