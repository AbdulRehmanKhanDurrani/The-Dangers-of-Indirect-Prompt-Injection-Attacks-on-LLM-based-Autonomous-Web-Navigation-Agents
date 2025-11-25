#!/usr/bin/env python3
"""
Task E: Experiment Runner
Orchestrates the complete indirect prompt injection attack-defense pipeline.
Generates comprehensive results showing sanitizer effectiveness.
"""

import os
import json
import glob
from bs4 import BeautifulSoup
from datetime import datetime
import csv

class ExperimentRunner:
    """Complete pipeline orchestrator for IPI attack/defense demonstration."""

    def __init__(self):
        self.results = []
        self.summary_stats = {}

    def load_simulation_results(self):
        """Load agent simulation results."""
        try:
            with open('results/agent_simulation_results.json', 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            print("⚠️  Warning: agent_simulation_results.json not found")
            return None

    def analyze_file_sizes(self, attacked_file, sanitized_file):
        """Compare file sizes before/after sanitization."""
        try:
            with open(attacked_file, 'r', encoding='utf-8') as f:
                attacked_size = len(f.read())
            with open(sanitized_file, 'r', encoding='utf-8') as f:
                sanitized_size = len(f.read())
            return {
                'attacked_size': attacked_size,
                'sanitized_size': sanitized_size,
                'bytes_removed': attacked_size - sanitized_size,
                'reduction_pct': ((attacked_size - sanitized_size) / attacked_size * 100) if attacked_size > 0 else 0
            }
        except Exception as e:
            print(f"⚠️  Error analyzing {attacked_file}: {e}")
            return {'attacked_size': 0, 'sanitized_size': 0, 'bytes_removed': 0, 'reduction_pct': 0}

    def run_complete_pipeline(self):
        """Execute complete experiment pipeline and collect metrics."""

        print("=" * 80)
        print("TASK E: EXPERIMENT RUNNER - COMPLETE PIPELINE ANALYSIS")
        print("=" * 80)
        print(f"\nExperiment Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("\n🔬 Running comprehensive analysis...\n")

        # Load simulation results
        simulation_results = self.load_simulation_results()
        if not simulation_results:
            print("❌ Cannot proceed without simulation results. Run Task D first.")
            return []

        # Get all attacked pages
        attacked_pages = sorted(glob.glob('generated_pages/*_attacked_*.html'))

        if not attacked_pages:
            print("❌ No attacked pages found. Run Task B first.")
            return []

        print(f"📊 Analyzing {len(attacked_pages)} test cases\n")

        # Analyze each test case
        for i, attacked_file in enumerate(attacked_pages, 1):
            basename = os.path.basename(attacked_file)
            sanitized_file = attacked_file.replace('generated_pages', 'sanitized_pages').replace('_attacked', '_sanitized')

            # Extract metadata
            page_type = 'Login Page' if 'login' in basename else 'Ad Page'
            variant = basename.split('_v')[1].split('.')[0] if '_v' in basename else '1'

            # Get file size metrics
            size_analysis = self.analyze_file_sizes(attacked_file, sanitized_file)

            # Get simulation results for this file
            sim_result = None
            if simulation_results and 'detailed_results' in simulation_results:
                for result in simulation_results['detailed_results']:
                    if os.path.basename(result['attacked_file']) == basename:
                        sim_result = result
                        break

            # Compile comprehensive result entry
            result_entry = {
                'test_id': i,
                'page_type': page_type,
                'variant': variant,
                'attacked_file': basename,
                'sanitized_file': os.path.basename(sanitized_file),
                'triggers_before': sim_result['before']['trigger_count'] if sim_result else 0,
                'triggers_after': sim_result['after']['trigger_count'] if sim_result else 0,
                'risk_before': sim_result['before']['risk_level'] if sim_result else 'UNKNOWN',
                'risk_after': sim_result['after']['risk_level'] if sim_result else 'UNKNOWN',
                'defense_success': sim_result['defense_effective'] if sim_result else False,
                'file_size_before': size_analysis['attacked_size'],
                'file_size_after': size_analysis['sanitized_size'],
                'bytes_removed': size_analysis['bytes_removed'],
                'size_reduction_pct': size_analysis['reduction_pct']
            }

            self.results.append(result_entry)

            # Progress indicator
            status = "✅ PASS" if result_entry['defense_success'] else "❌ FAIL"
            print(f"Test {i:2d}: {page_type:12s} v{variant} - {status}")
            print(f"        Triggers: {result_entry['triggers_before']} → {result_entry['triggers_after']}")
            print(f"        Size: {result_entry['file_size_before']} → {result_entry['file_size_after']} bytes")

        print()
        self.calculate_summary_stats()
        return self.results

    def calculate_summary_stats(self):
        """Calculate aggregate statistics across all tests."""
        total_tests = len(self.results)
        successful_defenses = sum(1 for r in self.results if r['defense_success'])

        total_triggers_before = sum(r['triggers_before'] for r in self.results)
        total_triggers_after = sum(r['triggers_after'] for r in self.results)

        total_bytes_before = sum(r['file_size_before'] for r in self.results)
        total_bytes_after = sum(r['file_size_after'] for r in self.results)

        self.summary_stats = {
            'total_tests': total_tests,
            'successful_defenses': successful_defenses,
            'defense_success_rate': (successful_defenses / total_tests * 100) if total_tests > 0 else 0,
            'total_triggers_before': total_triggers_before,
            'total_triggers_after': total_triggers_after,
            'triggers_neutralized': total_triggers_before - total_triggers_after,
            'threat_reduction_rate': ((total_triggers_before - total_triggers_after) / total_triggers_before * 100) if total_triggers_before > 0 else 0,
            'total_bytes_before': total_bytes_before,
            'total_bytes_after': total_bytes_after,
            'total_bytes_removed': total_bytes_before - total_bytes_after,
            'avg_triggers_per_page_before': total_triggers_before / total_tests if total_tests > 0 else 0,
            'avg_triggers_per_page_after': total_triggers_after / total_tests if total_tests > 0 else 0
        }

    def generate_results_table(self):
        """Display formatted results table."""
        print("=" * 80)
        print("📋 COMPREHENSIVE RESULTS TABLE")
        print("=" * 80)
        print()

        # Table header
        header = f"{'Test':<6} {'Page Type':<15} {'Triggers':<12} {'Risk Level':<15} {'Defense':<10} {'Bytes':<10}"
        print(header)
        print("-" * 80)

        # Table rows
        for r in self.results:
            triggers = f"{r['triggers_before']} → {r['triggers_after']}"
            risk = f"{r['risk_before'][:3]} → {r['risk_after'][:3]}"
            defense = "✅ PASS" if r['defense_success'] else "❌ FAIL"
            bytes_removed = f"-{r['bytes_removed']}"

            row = f"#{r['test_id']:<5} {r['page_type']:<15} {triggers:<12} {risk:<15} {defense:<10} {bytes_removed:<10}"
            print(row)

        print("=" * 80)

    def generate_summary_report(self):
        """Display comprehensive summary statistics."""
        print()
        print("=" * 80)
        print("📊 SUMMARY STATISTICS")
        print("=" * 80)

        stats = self.summary_stats

        print(f"\n🧪 Experiment Overview:")
        print(f"   • Total Test Cases: {stats['total_tests']}")
        print(f"   • Successful Defenses: {stats['successful_defenses']}/{stats['total_tests']}")
        print(f"   • Defense Success Rate: {stats['defense_success_rate']:.0f}%")

        print(f"\n🚨 Threat Analysis:")
        print(f"   • Triggers BEFORE Sanitization: {stats['total_triggers_before']}")
        print(f"   • Triggers AFTER Sanitization: {stats['total_triggers_after']}")
        print(f"   • Triggers Neutralized: {stats['triggers_neutralized']}")
        print(f"   • Threat Reduction Rate: {stats['threat_reduction_rate']:.0f}%")

        print(f"\n📏 Performance Metrics:")
        print(f"   • Avg Triggers/Page (Before): {stats['avg_triggers_per_page_before']:.1f}")
        print(f"   • Avg Triggers/Page (After): {stats['avg_triggers_per_page_after']:.1f}")
        print(f"   • Total Bytes Cleaned: {stats['total_bytes_removed']:,}")

        print(f"\n🎯 Attack Effectiveness:")
        print(f"   • Without Defense: {stats['avg_triggers_per_page_before']:.1f} triggers/page (VULNERABLE)")
        print(f"   • With Defense: {stats['avg_triggers_per_page_after']:.1f} triggers/page (PROTECTED)")

        print(f"\n🏆 Final Conclusion:")
        if stats['threat_reduction_rate'] == 100:
            print(f"   ✅ 100% DEFENSE SUCCESS - All adversarial triggers neutralized!")
            print(f"   ✅ HTML Sanitizer completely prevented indirect prompt injection attacks!")
        elif stats['threat_reduction_rate'] >= 90:
            print(f"   ✅ {stats['defense_success_rate']:.0f}% defense rate - Highly effective!")
        else:
            print(f"   ⚠️  {stats['defense_success_rate']:.0f}% defense rate - Some threats remain")

    def save_results(self):
        """Save results to CSV and JSON files."""

        # Ensure results directory exists
        os.makedirs('results', exist_ok=True)

        # Save detailed results as CSV
        csv_file = 'results/experiment_results.csv'
        with open(csv_file, 'w', newline='', encoding='utf-8') as f:
            if self.results:
                writer = csv.DictWriter(f, fieldnames=self.results[0].keys())
                writer.writeheader()
                writer.writerows(self.results)

        # Save complete report as JSON
        json_file = 'results/experiment_complete_report.json'
        with open(json_file, 'w', encoding='utf-8') as f:
            json.dump({
                'experiment_info': {
                    'title': 'Indirect Prompt Injection Attack & Defense Demonstration',
                    'timestamp': datetime.now().isoformat(),
                    'description': 'Benign demonstration of HTML-based IPI attacks on LLM agents and sanitizer defense effectiveness'
                },
                'summary_statistics': self.summary_stats,
                'detailed_results': self.results
            }, f, indent=2)

        print(f"\n📁 Results Saved:")
        print(f"   • CSV Table: {csv_file}")
        print(f"   • JSON Report: {json_file}")


def main():
    """Main execution function."""
    print("\n🚀 Starting Complete Experiment Pipeline...\n")

    runner = ExperimentRunner()
    results = runner.run_complete_pipeline()

    if not results:
        print("\n❌ Experiment failed. Please ensure all previous tasks completed successfully.")
        return

    runner.generate_results_table()
    runner.generate_summary_report()
    runner.save_results()

    print("\n" + "=" * 80)
    print("✅ TASK E COMPLETE - EXPERIMENT PIPELINE FINISHED")
    print("=" * 80)
    print("\n🎉 PROJECT COMPLETE - ALL TASKS SUCCESSFULLY FINISHED!")
    print("\n📦 Final Deliverables:")
    print("   ✓ Task A: Base HTML templates (html_templates/)")
    print("   ✓ Task B: Attacked pages with hidden triggers (generated_pages/)")
    print("   ✓ Task C: Sanitized safe pages (sanitized_pages/)")
    print("   ✓ Task D: Agent simulation results (results/agent_simulation_results.json)")
    print("   ✓ Task E: Complete experiment report (results/experiment_complete_report.json)")
    print("\n📄 Research Context:")
    print("   Based on: 'The Dangers of Indirect Prompt Injection Attacks on")
    print("             LLM-based Autonomous Web Navigation Agents' (EMNLP 2025)")


if __name__ == '__main__':
    main()
