from .base import TriageSession
from .analyzer import InterfaceAnalyzer
from .llm_analyzer import LLMAnalyzer
import re

class IfmgrTriageSession(TriageSession):
    def __init__(self, user_id):
        super().__init__(user_id)
        self.step = 0
        self.interface_type = None
        self.answers = {}
        self.analyzer = InterfaceAnalyzer()
        self.llm_analyzer = LLMAnalyzer()

    def handle_message(self, message):
        if self.step == 0:
            # Present the template to the user
            template = (
                "Please fill out the following template:\n\n"
                "Component: IFMGR\n"
                "Issue summary: [bond/swp/vlan/breakout] interface issue\n"
                "Issue details: [Provide details using keywords like oper-down/not created]\n\n"
                "Example:\n"
                "Component: IFMGR\n"
                "Issue summary: bond interface issue\n"
                "Issue details: Bond interface is oper-down after configuration\n\n"
                "_Type QUIT at any time to exit this triage session._"
            )
            self.step += 1
            return template
        
        elif self.step == 1:
            # Parse the template
            parse_result = self.parse_template(message)
            if parse_result['success']:
                self.answers['component'] = parse_result['component']
                self.answers['issue_summary'] = parse_result['issue_summary']
                self.answers['issue_details'] = parse_result['issue_details']
                self.interface_type = parse_result['interface_type']
                
                # Route to interface-specific logic
                return self.route_to_interface_logic()
            else:
                return f"Error parsing template: {parse_result['error']}\nPlease try again with the correct format."
        
        elif self.step >= 2:
            # Handle interface-specific steps
            return self.handle_interface_specific_step(message)
        
        else:
            return "Session finished. Start a new session if you have another issue."

    def parse_template(self, message):
        """Parse the user-provided template and extract information"""
        try:
            lines = message.strip().split('\n')
            component = None
            issue_summary = None
            issue_details = None
            
            for line in lines:
                line = line.strip()
                if line.lower().startswith('component:'):
                    component = line.split(':', 1)[1].strip()
                elif line.lower().startswith('issue summary:'):
                    issue_summary = line.split(':', 1)[1].strip()
                elif line.lower().startswith('issue details:'):
                    issue_details = line.split(':', 1)[1].strip()
            
            # Validate that all fields are present
            if not component or not issue_summary or not issue_details:
                return {
                    'success': False,
                    'error': 'Missing required fields. Please provide Component, Issue summary, and Issue details.'
                }
            
            # Determine interface type from issue summary
            interface_type = self.extract_interface_type(issue_summary)
            if not interface_type:
                return {
                    'success': False,
                    'error': 'Could not determine interface type from issue summary. Please specify one of: bond, swp, vlan, breakout'
                }
            
            return {
                'success': True,
                'component': component,
                'issue_summary': issue_summary,
                'issue_details': issue_details,
                'interface_type': interface_type
            }
        except Exception as e:
            return {
                'success': False,
                'error': f'Failed to parse template: {str(e)}'
            }

    def extract_interface_type(self, issue_summary):
        """Extract interface type from issue summary"""
        summary_lower = issue_summary.lower()
        
        if 'bond' in summary_lower:
            return 'bond'
        elif 'swp' in summary_lower:
            return 'swp'
        elif 'vlan' in summary_lower:
            return 'vlan'
        elif 'breakout' in summary_lower:
            return 'breakout'
        else:
            return None

    def route_to_interface_logic(self):
        """Route to appropriate interface-specific logic based on interface type"""
        if self.interface_type == 'bond':
            return self.handle_bond_interface()
        elif self.interface_type == 'swp':
            return self.handle_swp_interface()
        elif self.interface_type == 'vlan':
            return self.handle_vlan_interface()
        elif self.interface_type == 'breakout':
            return self.handle_breakout_interface()
        else:
            self.finished = True
            return "Unknown interface type. Session ended."
        self.step = 2

    def handle_bond_interface(self):
        """Handle bond interface specific logic"""
        self.step = 2
        self.answers['bucket'] = 'bond'
        
        triage_commands = [
            "show interface <bond_interface_name>",
            "show interface <bond_member_interfaces>",
            "show running-config interface <bond_interface_name>"
            "show lacp interface",
            "show lacp interface <bond_interface_name>",
            "ip -a -d link show <bond_interface_name>",
            "ip -a -d link show <bond_member_interfaces>",
            "tcpdump -nevvi <bond_member_interfaces>"
        ]
        
        prompt = (
            "=== BOND Interface Triage ===\n\n"
            f"Issue Summary: {self.answers['issue_summary']}\n"
            f"Issue Details: {self.answers['issue_details']}\n\n"
            "Please provide the following information/command outputs:\n" +
            "\n".join(f"{i+1}. {cmd}" for i, cmd in enumerate(triage_commands)) +
            "\n\nPlease paste the outputs or type 'done' when ready to generate the report."
        )
        
        return prompt

    def handle_swp_interface(self):
        """Handle swp interface specific logic"""
        self.step = 2
        self.answers['bucket'] = 'swp'
        
        triage_commands = [
            "show interface <swp_interface_name>",
            "ip -a -d link show <swp_interface_name>",
            "show interface status",
            "Check ifmgr error logs",
            "ethtool <swp_interface_name>"
        ]
        
        prompt = (
            "=== SWP Interface Triage ===\n\n"
            f"Issue Summary: {self.answers['issue_summary']}\n"
            f"Issue Details: {self.answers['issue_details']}\n\n"
            "Please provide the following information/command outputs:\n" +
            "\n".join(f"{i+1}. {cmd}" for i, cmd in enumerate(triage_commands)) +
            "\n\nPlease paste the outputs or type 'done' when ready to generate the report."
        )
        
        return prompt

    def handle_vlan_interface(self):
        """Handle vlan interface specific logic"""
        self.step = 2
        self.answers['bucket'] = 'vlan'
        
        triage_commands = [
            "show interface <vlan_interface_name>",
            "show vlan",
            "ip -a -d link show <vlan_interface_name>",
            "bridge vlan show",
            "Check ifmgr error logs"
        ]
        
        prompt = (
            "=== VLAN Interface Triage ===\n\n"
            f"Issue Summary: {self.answers['issue_summary']}\n"
            f"Issue Details: {self.answers['issue_details']}\n\n"
            "Please provide the following information/command outputs:\n" +
            "\n".join(f"{i+1}. {cmd}" for i, cmd in enumerate(triage_commands)) +
            "\n\nPlease paste the outputs or type 'done' when ready to generate the report."
        )
        
        return prompt

    def handle_breakout_interface(self):
        """Handle breakout interface specific logic"""
        self.step = 2
        self.answers['bucket'] = 'breakout'
        
        triage_commands = [
            "show interface <breakout_interface_name>",
            "show interface breakout",
            "ip -a -d link show <breakout_interface_name>",
            "Check platform configuration for breakout settings",
            "Check ifmgr error logs"
        ]
        
        prompt = (
            "=== BREAKOUT Interface Triage ===\n\n"
            f"Issue Summary: {self.answers['issue_summary']}\n"
            f"Issue Details: {self.answers['issue_details']}\n\n"
            "Please provide the following information/command outputs:\n" +
            "\n".join(f"{i+1}. {cmd}" for i, cmd in enumerate(triage_commands)) +
            "\n\nPlease paste the outputs or type 'done' when ready to generate the report."
        )
        
        return prompt

    def handle_interface_specific_step(self, message):
        """Handle messages during interface-specific triage steps"""
        self.step += 1
        print("In handle_interface_specific_step")
        if 'ANALYZE' in message.upper():
            # Analyze all collected outputs before generating report
            print("In if condition")
            if 'command_outputs' in self.answers and self.answers['command_outputs']:
                # Rule-based analysis
                print("In if condition 2")
                findings = self.analyzer.analyze_all_outputs(self.answers['command_outputs'])
                self.answers['analysis'] = findings
                
                # LLM analysis
                print("In if condition 3")
                issue_context = f"{self.answers.get('issue_summary', '')} - {self.answers.get('issue_details', '')}"
                llm_analysis = self.llm_analyzer.analyze_multiple_outputs(
                    self.answers['command_outputs'],
                    issue_summary=issue_context
                )
                self.answers['llm_analysis'] = llm_analysis
            self.finished = True
            return self.generate_report()
        else:
            # Store the command outputs
            if 'command_outputs' not in self.answers:
                self.answers['command_outputs'] = []
            self.answers['command_outputs'].append(message)
            print(self.answers['command_outputs'])
            return "Output received. Type 'ANALYZE' when you've provided all the information, or paste more outputs."

    def generate_report(self):
        """Generate JIRA report with all collected information"""
        report = (
            "=== JIRA REPORT ===\n\n"
            f"Component: {self.answers.get('component', 'IFMGR')}\n"
            f"Interface Type: {self.interface_type}\n"
            f"Issue Summary: {self.answers.get('issue_summary', 'N/A')}\n"
            f"Issue Details: {self.answers.get('issue_details', 'N/A')}\n"
            f"Bucket: {self.answers.get('bucket', 'N/A')}\n\n"
        )
        
        # Add automated analysis if available
        if 'analysis' in self.answers:
            report += "\n" + "="*50 + "\n"
            report += "RULE-BASED ANALYSIS\n"
            report += "="*50 + "\n\n"
            report += self.analyzer.format_findings(self.answers['analysis'])
            report += "\n" + "="*50 + "\n\n"
        
        # Add LLM analysis if available
        if 'llm_analysis' in self.answers:
            report += "\n" + "="*50 + "\n"
            report += "LLM ANALYSIS (Gemma-2b via Ollama)\n"
            report += "="*50 + "\n\n"
            report += self.answers['llm_analysis']
            report += "\n" + "="*50 + "\n\n"
        
        if 'command_outputs' in self.answers and self.answers['command_outputs']:
            report += "Command Outputs:\n"
            for i, output in enumerate(self.answers['command_outputs'], 1):
                report += f"\nOutput {i}:\n{output}\n"
        
        report += "\n(Please copy this into your JIRA ticket.)"
        return report
