#!/usr/bin/env python3
"""
Verification script to check if this repository is distinct from fitness-tracker
or just a copy. Analyzes git history, file structure, and content differences.
"""

import os
import subprocess
import json
from pathlib import Path
from collections import defaultdict
import re

def run_git_command(cmd):
    """Run a git command and return output"""
    try:
        result = subprocess.run(
            cmd, shell=True, capture_output=True, text=True, check=True
        )
        return result.stdout.strip()
    except subprocess.CalledProcessError as e:
        return None

def get_git_info():
    """Get git commit history and info"""
    print("=" * 80)
    print("GIT HISTORY ANALYSIS")
    print("=" * 80)
    
    # Get commit log
    commits = run_git_command("git log --oneline --all")
    if commits:
        print("\n📝 Commit History:")
        for line in commits.split('\n')[:10]:
            print(f"  {line}")
    
    # Get initial commit details
    initial_commit = run_git_command("git log --reverse --format='%H|%s|%an|%ad' --date=short | head -1")
    if initial_commit:
        parts = initial_commit.split('|')
        print(f"\n🔍 Initial Commit:")
        print(f"  Hash: {parts[0][:8]}...")
        print(f"  Message: {parts[1]}")
        print(f"  Author: {parts[2]}")
        print(f"  Date: {parts[3]}")
    
    # Get file count in initial commit
    initial_hash = run_git_command("git log --reverse --format='%H' | head -1")
    if initial_hash:
        file_count = run_git_command(f"git show --stat {initial_hash.strip()} | tail -1")
        print(f"\n📊 Initial Commit Stats:")
        print(f"  {file_count}")
    
    # Get remotes
    remotes = run_git_command("git remote -v")
    print(f"\n🌐 Git Remotes:")
    if remotes:
        for line in remotes.split('\n'):
            print(f"  {line}")
    else:
        print("  No remotes configured")
    
    return initial_commit

def analyze_file_structure():
    """Analyze the file structure for fitness-tracker vs race-strategy indicators"""
    print("\n" + "=" * 80)
    print("FILE STRUCTURE ANALYSIS")
    print("=" * 80)
    
    indicators = {
        'race_strategy': [],
        'fitness_tracker': [],
        'health_tracker': [],
        'health_main': []
    }
    
    # Search for key files
    root = Path('.')
    
    # Check for main backend files
    backend_files = list((root / 'backend').glob('*.py')) if (root / 'backend').exists() else []
    
    print(f"\n📁 Backend Python Files ({len(backend_files)}):")
    for f in sorted(backend_files):
        name = f.name
        if 'race' in name.lower() or 'strategy' in name.lower():
            indicators['race_strategy'].append(str(f))
            print(f"  ✅ {name} (race-strategy related)")
        elif 'health' in name.lower() or 'fitness' in name.lower():
            indicators['fitness_tracker'].append(str(f))
            print(f"  ⚠️  {name} (fitness-tracker related)")
        else:
            print(f"  • {name}")
    
    # Check for main entry point
    print(f"\n🎯 Main Entry Points:")
    main_files = [
        'backend/race_strategy_main.py',
        'backend/health_main.py',
        'backend/main.py'
    ]
    for f in main_files:
        if Path(f).exists():
            size = Path(f).stat().st_size
            print(f"  ✅ {f} ({size:,} bytes)")
        else:
            print(f"  ❌ {f} (not found)")
    
    return indicators

def check_hardcoded_paths():
    """Check for hardcoded paths from fitness-tracker"""
    print("\n" + "=" * 80)
    print("HARDCODED PATH ANALYSIS")
    print("=" * 80)
    
    problematic_paths = []
    fitness_tracker_refs = []
    
    # Search for hardcoded paths
    root = Path('.')
    
    # Common patterns to search for
    patterns = [
        r'/Users/lmeng/fitness-tracker',
        r'fitness-tracker',
        r'health_main',
        r'health_tracker',
    ]
    
    print(f"\n🔍 Searching for problematic references...")
    
    for pattern in patterns:
        matches = []
        for ext in ['.py', '.md', '.sh', '.yaml', '.yml', '.json']:
            for file_path in root.rglob(f'*{ext}'):
                if 'venv' in str(file_path) or 'node_modules' in str(file_path):
                    continue
                try:
                    content = file_path.read_text(encoding='utf-8', errors='ignore')
                    if re.search(pattern, content, re.IGNORECASE):
                        lines = content.split('\n')
                        matching_lines = [
                            (i+1, line.strip()) 
                            for i, line in enumerate(lines) 
                            if re.search(pattern, line, re.IGNORECASE)
                        ]
                        matches.append((str(file_path), matching_lines))
                except:
                    pass
        
        if matches:
            print(f"\n  Pattern: '{pattern}'")
            print(f"  Found in {len(matches)} file(s):")
            for file_path, lines in matches[:5]:  # Show first 5 files
                print(f"    • {file_path}")
                for line_num, line in lines[:2]:  # Show first 2 lines per file
                    print(f"      Line {line_num}: {line[:80]}...")
            if len(matches) > 5:
                print(f"    ... and {len(matches) - 5} more files")
            
            if pattern == '/Users/lmeng/fitness-tracker':
                problematic_paths.extend(matches)
            if 'fitness-tracker' in pattern.lower():
                fitness_tracker_refs.extend(matches)
    
    return problematic_paths, fitness_tracker_refs

def check_render_config():
    """Check render.yaml for fitness-tracker references"""
    print("\n" + "=" * 80)
    print("DEPLOYMENT CONFIG ANALYSIS")
    print("=" * 80)
    
    render_file = Path('render.yaml')
    if render_file.exists():
        content = render_file.read_text()
        print(f"\n📄 render.yaml analysis:")
        
        # Check for service name
        if 'race-strategy' in content.lower():
            print("  ✅ Uses 'race-strategy-planner' naming")
        elif 'fitness-tracker' in content.lower():
            print("  ⚠️  Still references 'fitness-tracker'")
        
        # Check for main file
        if 'race_strategy_main' in content:
            print("  ✅ Uses race_strategy_main.py")
        elif 'health_main' in content:
            print("  ⚠️  Still references health_main.py")
        
        # Check start command
        start_match = re.search(r'startCommand:\s*(.+)', content)
        if start_match:
            start_cmd = start_match.group(1)
            print(f"  📝 Start command: {start_cmd.strip()}")
    else:
        print("  ❌ render.yaml not found")

def check_readme():
    """Check README for project identity"""
    print("\n" + "=" * 80)
    print("PROJECT IDENTITY ANALYSIS")
    print("=" * 80)
    
    readme = Path('README.md')
    if readme.exists():
        content = readme.read_text()
        
        print(f"\n📖 README.md analysis:")
        
        # Check title
        title_match = re.search(r'^#\s+(.+)', content, re.MULTILINE)
        if title_match:
            print(f"  Title: {title_match.group(1)}")
        
        # Count references
        race_strategy_count = len(re.findall(r'race.strategy|race-strategy', content, re.IGNORECASE))
        fitness_tracker_count = len(re.findall(r'fitness-tracker|health.tracker', content, re.IGNORECASE))
        
        print(f"  'Race Strategy' mentions: {race_strategy_count}")
        print(f"  'Fitness Tracker' mentions: {fitness_tracker_count}")
        
        if race_strategy_count > fitness_tracker_count:
            print("  ✅ README focuses on race strategy")
        elif fitness_tracker_count > race_strategy_count:
            print("  ⚠️  README still references fitness-tracker heavily")
    else:
        print("  ❌ README.md not found")

def generate_report(initial_commit, indicators, problematic_paths, fitness_tracker_refs):
    """Generate final summary report"""
    print("\n" + "=" * 80)
    print("SUMMARY REPORT")
    print("=" * 80)
    
    # Check if initial commit indicates a copy
    is_copy = False
    if initial_commit and 'copy' in initial_commit.lower() and 'fitness-tracker' in initial_commit.lower():
        is_copy = True
        print("\n⚠️  WARNING: Initial commit message indicates this is a COPY from fitness-tracker")
    
    # Count issues
    path_issues = len(problematic_paths)
    ref_issues = len(set([f[0] for f in fitness_tracker_refs]))
    
    print(f"\n📊 Issues Found:")
    print(f"  • Hardcoded paths: {path_issues} file(s)")
    print(f"  • Fitness-tracker references: {ref_issues} file(s)")
    print(f"  • Race-strategy files: {len(indicators['race_strategy'])}")
    print(f"  • Fitness-tracker files: {len(indicators['fitness_tracker'])}")
    
    # Overall assessment
    print(f"\n🎯 Overall Assessment:")
    
    if is_copy and path_issues > 20 and ref_issues > 10:
        print("  ❌ This appears to be a DIRECT COPY with minimal changes")
        print("  📝 Recommendation: Significant cleanup needed to establish distinct identity")
    elif is_copy and (path_issues < 10 or ref_issues < 5):
        print("  ⚠️  This is a copy but has been partially adapted")
        print("  📝 Recommendation: Complete cleanup of remaining references")
    elif not is_copy and path_issues < 5:
        print("  ✅ This appears to be a distinct project")
        print("  📝 Recommendation: Minor cleanup of any remaining references")
    else:
        print("  ⚠️  Mixed state - some adaptation but still has copy indicators")
        print("  📝 Recommendation: Review and clean up remaining references")
    
    # Recommendations
    print(f"\n💡 Recommendations:")
    print(f"  1. Replace all hardcoded paths with relative paths or environment variables")
    print(f"  2. Update all 'fitness-tracker' references to 'race-strategy-planner'")
    print(f"  3. Update render.yaml and deployment docs")
    print(f"  4. Create a new commit that establishes this as a distinct project")
    print(f"  5. Consider rewriting git history if this should be a fresh start")

def main():
    print("\n" + "=" * 80)
    print("REPOSITORY ORIGINALITY VERIFICATION")
    print("=" * 80)
    print("\nThis script analyzes whether this repository is distinct from")
    print("the original fitness-tracker or just a copy.\n")
    
    # Run all analyses
    initial_commit = get_git_info()
    indicators = analyze_file_structure()
    problematic_paths, fitness_tracker_refs = check_hardcoded_paths()
    check_render_config()
    check_readme()
    
    # Generate final report
    generate_report(initial_commit, indicators, problematic_paths, fitness_tracker_refs)
    
    print("\n" + "=" * 80)
    print("Analysis complete!")
    print("=" * 80 + "\n")

if __name__ == "__main__":
    main()
