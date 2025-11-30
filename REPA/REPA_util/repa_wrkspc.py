import os

base_path = os.path.dirname(os.path.abspath(__file__))

folders = [
    'docs',
    'docs/standards',
    'src',
    'include',
    'tests',
    'validation',
    'data/input',
    'data/output',
    'build',
    'logs',
    'config',
    'security',
    'compliance',
    'risk',
    'audit',
    'deployment',
    'training',
    'REPA'
]

docs_files = [
    'docs/architecture.md',
    'docs/requirements.md',
    'docs/compliance_report.md',
    'docs/user_manual.md',
    'docs/test_plan.md',
    'docs/standards/mil-std.md',
    'docs/standards/nato.md',
    'README.md',
    'CHANGELOG.md',
    'LICENSE',
    'security/threat_model.md',
    'compliance/certification.md',
    'risk/assessment.md',
    'audit/audit_trail.md',
    'deployment/deployment_guide.md',
    'training/operator_training.md',
    'REPA/README.md'
]

def create_structure():
    for folder in folders:
        os.makedirs(os.path.join(base_path, folder), exist_ok=True)
    for file in docs_files:
        file_path = os.path.join(base_path, file)
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write('#Placeholder\n')

if __name__ == '__main__':
    create_structure()
    print('Workspace structure created successfully.')