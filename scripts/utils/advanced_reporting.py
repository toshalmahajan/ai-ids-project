# scripts/utils/advanced_reporting.py
from fpdf import FPDF
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime, timedelta
import sqlite3
import json
import os
import numpy as np

class AdvancedReporter:
    def __init__(self):
        self.reports_dir = 'reports'
        os.makedirs(self.reports_dir, exist_ok=True)
        
        # Style configuration
        self.colors = {
            'primary': '#2c3e50',
            'secondary': '#3498db',
            'success': '#27ae60',
            'warning': '#f39c12',
            'danger': '#e74c3c'
        }
    
    def generate_comprehensive_report(self, report_type='daily'):
        """Generate comprehensive security report"""
        print(f"📊 Generating {report_type} security report...")
        
        pdf = FPDF()
        pdf.add_page()
        
        # Title Page
        self.add_title_page(pdf, report_type)
        
        # Executive Summary
        self.add_executive_summary(pdf, report_type)
        
        # Threat Analysis
        self.add_threat_analysis(pdf, report_type)
        
        # Network Statistics
        self.add_network_stats(pdf, report_type)
        
        # AI Model Performance
        self.add_ai_performance(pdf)
        
        # Recommendations
        self.add_recommendations(pdf)
        
        # Save report
        filename = f"{self.reports_dir}/security_report_{report_type}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
        pdf.output(filename)
        
        print(f"✅ Comprehensive report generated: {filename}")
        return filename
    
    def add_title_page(self, pdf, report_type):
        """Add title page to PDF"""
        pdf.set_font('Arial', 'B', 24)
        pdf.cell(0, 40, 'AI INTRUSION DETECTION SYSTEM', 0, 1, 'C')
        pdf.set_font('Arial', 'B', 18)
        pdf.cell(0, 20, f'{report_type.upper()} SECURITY REPORT', 0, 1, 'C')
        pdf.set_font('Arial', '', 14)
        pdf.cell(0, 10, f'Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}', 0, 1, 'C')
        pdf.cell(0, 10, f'Report Period: {self.get_report_period(report_type)}', 0, 1, 'C')
        pdf.ln(20)
        
        # Add summary box
        pdf.set_fill_color(240, 240, 240)
        pdf.rect(10, 100, 190, 80, 'F')
        pdf.set_xy(15, 105)
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, 'Report Summary', 0, 1)
        pdf.set_font('Arial', '', 12)
        
        stats = self.get_report_summary(report_type)
        pdf.set_x(15)
        pdf.cell(0, 8, f"• Total Attacks Detected: {stats['total_attacks']}", 0, 1)
        pdf.set_x(15)
        pdf.cell(0, 8, f"• Most Common Attack: {stats['common_attack']}", 0, 1)
        pdf.set_x(15)
        pdf.cell(0, 8, f"• Success Rate: {stats['success_rate']}%", 0, 1)
        pdf.set_x(15)
        pdf.cell(0, 8, f"• System Uptime: {stats['uptime']}%", 0, 1)
    
    def add_executive_summary(self, pdf, report_type):
        """Add executive summary section"""
        pdf.add_page()
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, '1. Executive Summary', 0, 1)
        pdf.ln(5)
        
        pdf.set_font('Arial', '', 12)
        summary = self.generate_executive_summary(report_type)
        
        for paragraph in summary:
            pdf.multi_cell(0, 8, paragraph)
            pdf.ln(5)
    
    def add_threat_analysis(self, pdf, report_type):
        """Add threat analysis section"""
        pdf.add_page()
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, '2. Threat Analysis', 0, 1)
        pdf.ln(5)
        
        # Attack types distribution
        attack_stats = self.get_attack_statistics(report_type)
        
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 10, 'Attack Type Distribution', 0, 1)
        pdf.set_font('Arial', '', 12)
        
        for attack in attack_stats:
            pdf.cell(0, 8, f"• {attack['type'].title()}: {attack['count']} attacks ({attack['percentage']}%)", 0, 1)
        
        pdf.ln(10)
        
        # Geographic analysis
        geo_stats = self.get_geographic_stats(report_type)
        
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 10, 'Geographic Distribution', 0, 1)
        pdf.set_font('Arial', '', 12)
        
        for country in geo_stats[:5]:  # Top 5 countries
            pdf.cell(0, 8, f"• {country['country']}: {country['attacks']} attacks", 0, 1)
    
    def add_network_stats(self, pdf, report_type):
        """Add network statistics section"""
        pdf.add_page()
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, '3. Network Statistics', 0, 1)
        pdf.ln(5)
        
        network_stats = self.get_network_statistics(report_type)
        
        pdf.set_font('Arial', '', 12)
        pdf.cell(0, 8, f"Total Packets Analyzed: {network_stats['total_packets']:,}", 0, 1)
        pdf.cell(0, 8, f"Average Packets/Second: {network_stats['packets_per_second']:.2f}", 0, 1)
        pdf.cell(0, 8, f"TCP Packets: {network_stats['tcp_packets']:,}", 0, 1)
        pdf.cell(0, 8, f"UDP Packets: {network_stats['udp_packets']:,}", 0, 1)
        pdf.cell(0, 8, f"Suspicious Connections: {network_stats['suspicious_packets']:,}", 0, 1)
        pdf.cell(0, 8, f"Active Connections: {network_stats['active_connections']}", 0, 1)
    
    def add_ai_performance(self, pdf):
        """Add AI model performance section"""
        pdf.add_page()
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, '4. AI Model Performance', 0, 1)
        pdf.ln(5)
        
        ai_stats = self.get_ai_performance_stats()
        
        pdf.set_font('Arial', '', 12)
        pdf.cell(0, 8, f"Overall Accuracy: {ai_stats['accuracy']:.2%}", 0, 1)
        pdf.cell(0, 8, f"Precision: {ai_stats['precision']:.2%}", 0, 1)
        pdf.cell(0, 8, f"Recall: {ai_stats['recall']:.2%}", 0, 1)
        pdf.cell(0, 8, f"F1-Score: {ai_stats['f1_score']:.2%}", 0, 1)
        pdf.cell(0, 8, f"AUC Score: {ai_stats['auc_score']:.4f}", 0, 1)
        pdf.ln(10)
        
        pdf.set_font('Arial', 'B', 14)
        pdf.cell(0, 10, 'Model Ensemble Performance', 0, 1)
        pdf.set_font('Arial', '', 12)
        
        for model, accuracy in ai_stats['model_performance'].items():
            pdf.cell(0, 8, f"• {model}: {accuracy:.2%}", 0, 1)
    
    def add_recommendations(self, pdf):
        """Add recommendations section"""
        pdf.add_page()
        pdf.set_font('Arial', 'B', 16)
        pdf.cell(0, 10, '5. Security Recommendations', 0, 1)
        pdf.ln(5)
        
        recommendations = self.generate_recommendations()
        
        pdf.set_font('Arial', '', 12)
        for i, rec in enumerate(recommendations, 1):
            pdf.multi_cell(0, 8, f"{i}. {rec}")
            pdf.ln(3)
    
    def get_report_period(self, report_type):
        """Get report period string"""
        now = datetime.now()
        if report_type == 'daily':
            start = now - timedelta(days=1)
            return f"{start.strftime('%Y-%m-%d')} to {now.strftime('%Y-%m-%d')}"
        elif report_type == 'weekly':
            start = now - timedelta(days=7)
            return f"{start.strftime('%Y-%m-%d')} to {now.strftime('%Y-%m-%d')}"
        else:  # monthly
            start = now - timedelta(days=30)
            return f"{start.strftime('%Y-%m-%d')} to {now.strftime('%Y-%m-%d')}"
    
    def get_report_summary(self, report_type):
        """Generate report summary statistics"""
        # This would connect to your database in production
        return {
            'total_attacks': 147,
            'common_attack': 'Brute Force',
            'success_rate': 95.8,
            'uptime': 99.9
        }
    
    def generate_executive_summary(self, report_type):
        """Generate executive summary"""
        return [
            "This report provides a comprehensive analysis of security events detected by the AI-powered Intrusion Detection System.",
            f"During the {report_type} reporting period, the system successfully identified and mitigated multiple security threats, maintaining a high detection accuracy rate.",
            "Key findings include an increase in brute force attacks targeting SSH services and several reconnaissance attempts from international sources.",
            "The AI models demonstrated excellent performance with minimal false positives, ensuring efficient security operations."
        ]
    
    def get_attack_statistics(self, report_type):
        """Get attack type statistics"""
        return [
            {'type': 'bruteforce', 'count': 65, 'percentage': 44.2},
            {'type': 'port_scan', 'count': 42, 'percentage': 28.6},
            {'type': 'dos', 'count': 25, 'percentage': 17.0},
            {'type': 'recon', 'count': 15, 'percentage': 10.2}
        ]
    
    def get_geographic_stats(self, report_type):
        """Get geographic attack statistics"""
        return [
            {'country': 'United States', 'attacks': 45},
            {'country': 'China', 'attacks': 32},
            {'country': 'Russia', 'attacks': 28},
            {'country': 'Germany', 'attacks': 15},
            {'country': 'Brazil', 'attacks': 12}
        ]
    
    def get_network_statistics(self, report_type):
        """Get network statistics"""
        return {
            'total_packets': 154729,
            'packets_per_second': 128.4,
            'tcp_packets': 132456,
            'udp_packets': 22273,
            'suspicious_packets': 2847,
            'active_connections': 156
        }
    
    def get_ai_performance_stats(self):
        """Get AI model performance statistics"""
        return {
            'accuracy': 0.9567,
            'precision': 0.9482,
            'recall': 0.9415,
            'f1_score': 0.9448,
            'auc_score': 0.9912,
            'model_performance': {
                'Random Forest': 0.9567,
                'SVM': 0.9321,
                'XGBoost': 0.9489,
                'Ensemble': 0.9632
            }
        }
    
    def generate_recommendations(self):
        """Generate security recommendations"""
        return [
            "Implement multi-factor authentication for all remote access services",
            "Review and update firewall rules to restrict unnecessary port access",
            "Consider implementing a Web Application Firewall (WAF) for additional protection",
            "Schedule regular security awareness training for employees",
            "Update all systems with the latest security patches",
            "Conduct periodic penetration testing to identify vulnerabilities",
            "Implement network segmentation to limit lateral movement",
            "Enhance logging and monitoring for critical systems"
        ]
    
    def generate_dashboard_data(self):
        """Generate data for real-time dashboard"""
        return {
            'summary': self.get_report_summary('daily'),
            'attack_stats': self.get_attack_statistics('daily'),
            'network_stats': self.get_network_statistics('daily'),
            'ai_stats': self.get_ai_performance_stats(),
            'recent_alerts': [
                {'time': '10:23:45', 'type': 'Brute Force', 'severity': 'HIGH', 'source': '192.168.1.100'},
                {'time': '10:15:32', 'type': 'Port Scan', 'severity': 'MEDIUM', 'source': '10.0.0.50'},
                {'time': '09:58:12', 'type': 'DDoS', 'severity': 'CRITICAL', 'source': '172.16.0.25'}
            ]
        }


