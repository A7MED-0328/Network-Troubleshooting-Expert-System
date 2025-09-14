import sys
import json
import hashlib
from PyQt5.QtWidgets import (
    QApplication, QWidget, QLabel, QVBoxLayout, QRadioButton,
    QPushButton, QMessageBox, QScrollArea, QButtonGroup,
    QDialog, QTextEdit, QHBoxLayout, QGroupBox, QLineEdit,
    QTabWidget, QTableWidget, QTableWidgetItem, QHeaderView,
    QSplitter, QListWidget, QFormLayout, QDialogButtonBox
)
from PyQt5.QtCore import Qt, QSettings
from PyQt5.QtGui import QFont

# ==========================
# Utility Functions
# ==========================

def load_rules(file_path):
    try:
        with open(file_path, 'r') as file:
            return json.load(file)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        QMessageBox.critical(None, "Error", "Invalid JSON format in rules file.")
        return []

def save_rules(file_path, rules):
    try:
        with open(file_path, 'w') as file:
            json.dump(rules, file, indent=4)
        return True
    except Exception as e:
        QMessageBox.critical(None, "Error", f"Failed to save rules: {str(e)}")
        return False

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# ==========================
# Authentication System
# ==========================

class LoginDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Authentication Required")
        self.setModal(True)
        self.setup_ui()
        
        # Load saved credentials
        self.settings = QSettings("NetworkExpert", "Auth")
        self.saved_username = self.settings.value("username", "")
        self.saved_password_hash = self.settings.value("password_hash", "")
        
        if self.saved_username:
            self.username_edit.setText(self.saved_username)
            self.remember_check.setChecked(True)
    
    def setup_ui(self):
        layout = QVBoxLayout()
        
        form_layout = QFormLayout()
        self.username_edit = QLineEdit()
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.Password)
        form_layout.addRow("Username:", self.username_edit)
        form_layout.addRow("Password:", self.password_edit)
        
        self.remember_check = QRadioButton("Remember credentials")
        self.remember_check.setChecked(False)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.authenticate)
        buttons.rejected.connect(self.reject)
        
        layout.addLayout(form_layout)
        layout.addWidget(self.remember_check)
        layout.addWidget(buttons)
        
        self.setLayout(layout)
    
    def authenticate(self):
        username = self.username_edit.text().strip()
        password = self.password_edit.text()
        
        if not username or not password:
            QMessageBox.warning(self, "Error", "Please enter both username and password.")
            return
            
        password_hash = hash_password(password)
        
        # For demo purposes, accept any non-empty credentials
        # In a real system, you'd verify against a database
        if username and password:
            if self.remember_check.isChecked():
                self.settings.setValue("username", username)
                self.settings.setValue("password_hash", password_hash)
            else:
                self.settings.remove("username")
                self.settings.remove("password_hash")
                
            self.accept()
        else:
            QMessageBox.warning(self, "Error", "Invalid credentials.")

# ==========================
# Rule Editor
# ==========================

class RuleEditorDialog(QDialog):
    def __init__(self, rules, parent=None):
        super().__init__(parent)
        self.rules = rules
        self.setWindowTitle("Rule Editor")
        self.setMinimumSize(800, 600)
        self.setup_ui()
        self.populate_rules_list()
    
    def setup_ui(self):
        layout = QHBoxLayout()
        
        # Left side: Rules list
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        
        self.rules_list = QListWidget()
        self.rules_list.currentRowChanged.connect(self.display_rule)
        left_layout.addWidget(QLabel("Rules:"))
        left_layout.addWidget(self.rules_list)
        
        add_btn = QPushButton("Add New Rule")
        add_btn.clicked.connect(self.add_new_rule)
        left_layout.addWidget(add_btn)
        
        delete_btn = QPushButton("Delete Selected Rule")
        delete_btn.clicked.connect(self.delete_rule)
        left_layout.addWidget(delete_btn)
        
        left_widget.setLayout(left_layout)
        
        # Right side: Rule editor
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        
        self.id_edit = QLineEdit()
        self.conditions_edit = QLineEdit()
        self.conclusion_edit = QLineEdit()
        self.solution_edit = QTextEdit()
        
        form_layout = QFormLayout()
        form_layout.addRow("Rule ID:", self.id_edit)
        form_layout.addRow("Conditions (comma-separated):", self.conditions_edit)
        form_layout.addRow("Conclusion:", self.conclusion_edit)
        form_layout.addRow("Solution:", self.solution_edit)
        
        right_layout.addLayout(form_layout)
        
        save_btn = QPushButton("Save Changes")
        save_btn.clicked.connect(self.save_rule)
        right_layout.addWidget(save_btn)
        
        right_widget.setLayout(right_layout)
        
        # Split layout
        splitter = QSplitter(Qt.Horizontal)
        splitter.addWidget(left_widget)
        splitter.addWidget(right_widget)
        splitter.setSizes([200, 600])
        
        layout.addWidget(splitter)
        self.setLayout(layout)
    
    def populate_rules_list(self):
        self.rules_list.clear()
        for rule in self.rules:
            self.rules_list.addItem(f"{rule['id']}: {rule['conclusion']}")
    
    def display_rule(self, index):
        if index < 0 or index >= len(self.rules):
            return
            
        rule = self.rules[index]
        self.id_edit.setText(rule.get('id', ''))
        self.conditions_edit.setText(', '.join(rule.get('conditions', [])))
        self.conclusion_edit.setText(rule.get('conclusion', ''))
        self.solution_edit.setPlainText(rule.get('solution', ''))
    
    def add_new_rule(self):
        new_rule = {
            "id": f"R{len(self.rules) + 1}",
            "conditions": [],
            "conclusion": "New Conclusion",
            "solution": "New Solution"
        }
        self.rules.append(new_rule)
        self.populate_rules_list()
        self.rules_list.setCurrentRow(len(self.rules) - 1)
    
    def delete_rule(self):
        current_row = self.rules_list.currentRow()
        if current_row < 0:
            return
            
        reply = QMessageBox.question(self, "Confirm Delete", 
                                    "Are you sure you want to delete this rule?",
                                    QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            del self.rules[current_row]
            self.populate_rules_list()
    
    def save_rule(self):
        current_row = self.rules_list.currentRow()
        if current_row < 0:
            return
            
        rule = self.rules[current_row]
        rule['id'] = self.id_edit.text()
        rule['conditions'] = [cond.strip() for cond in self.conditions_edit.text().split(',') if cond.strip()]
        rule['conclusion'] = self.conclusion_edit.text()
        rule['solution'] = self.solution_edit.toPlainText()
        
        self.populate_rules_list()
        QMessageBox.information(self, "Success", "Rule saved successfully.")

# ==========================
# Inference Engine
# ==========================

def calculate_confidence(facts, conditions):
    matched = len(facts.intersection(conditions))
    total = len(conditions)
    return (matched / total) * 100 if total > 0 else 0

def match_rules(facts, rules):
    matched_rules = []
    for rule in rules:
        conditions = set(rule.get("conditions", []))
        confidence = calculate_confidence(facts, conditions)
        if confidence > 0:  # At least one condition matches
            matched_rules.append({
                "id": rule["id"],
                "conclusion": rule["conclusion"],
                "solution": rule["solution"],
                "conditions": list(conditions),
                "confidence": confidence
            })
    # Sort by confidence descending
    matched_rules.sort(key=lambda r: r["confidence"], reverse=True)
    return matched_rules

# ==========================
# Result Window
# ==========================

class ResultDialog(QDialog):
    def __init__(self, matched_rules, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Diagnosis Results")
        self.setMinimumSize(500, 400)

        layout = QVBoxLayout()

        if not matched_rules:
            label = QLabel("<h3>No specific problem detected.</h3>"
                           "<p>Suggestions: Check cables, restart router, and verify settings.</p>")
            layout.addWidget(label)
        else:
            text_area = QTextEdit()
            text_area.setReadOnly(True)
            result_text = "<h2>Possible Issues:</h2><hr>"
            for rule in matched_rules:
                color = "green" if rule["confidence"] == 100 else "orange"
                result_text += (f"<p><b>{rule['conclusion']}</b> "
                                f"(<span style='color:{color};'>Confidence: {rule['confidence']:.1f}%</span>)<br>"
                                f"<b>Fix:</b> {rule['solution']}<br>"
                                f"<b>Matched Conditions:</b> {', '.join(rule['conditions'])}</p><hr>")
            text_area.setHtml(result_text)
            layout.addWidget(text_area)

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.close)
        layout.addWidget(close_btn)

        self.setLayout(layout)

# ==========================
# Main Application Window
# ==========================

class ExpertSystemGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Network Troubleshooting Expert System")
        self.setMinimumSize(800, 600)
        
        self.rules_file = "rules.json"
        self.rules = load_rules(self.rules_file)
        self.facts = set()
        self.questions = self.extract_questions_from_rules()
        
        self.button_groups = {}
        self.init_ui()
    
    def extract_questions_from_rules(self):
        # Extract all unique conditions from rules
        all_conditions = set()
        for rule in self.rules:
            all_conditions.update(rule.get("conditions", []))
        
        # Map conditions to human-readable questions
        condition_to_question = {
            "no_internet": "Do you have internet access?",
            "cannot_ping_gateway": "Can you ping the default gateway?",
            "cannot_access_websites": "Can you access websites by their domain name (e.g., google.com)?",
            "wifi_signal_weak": "Is your Wi-Fi signal weak?",
            "ethernet_unplugged": "Is the Ethernet cable unplugged?",
            "ip_conflict": "Is there an IP address conflict warning on your system?",
            "slow_internet": "Is your internet connection slow?",
            "can_ping_gateway": "Can you ping the default gateway?",
            "internet_working": "Do you have internet access?"
        }
        
        # Create questions dictionary
        questions = {}
        for condition in all_conditions:
            if condition in condition_to_question:
                question_text = condition_to_question[condition]
                # Determine positive/negative mapping
                if condition.startswith("no_") or condition.startswith("cannot_"):
                    questions[question_text] = (None, condition)
                else:
                    questions[question_text] = (condition, None)
        
        return questions
    
    def init_ui(self):
        main_layout = QVBoxLayout()
        
        # Create tabs
        tabs = QTabWidget()
        
        # Diagnosis tab
        diagnosis_tab = QWidget()
        diagnosis_layout = QVBoxLayout()
        
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_content = QWidget()
        scroll_layout = QVBoxLayout(scroll_content)
        
        for question, _ in self.questions.items():
            group_box = QGroupBox(question)
            box_layout = QHBoxLayout()
            
            yes_btn = QRadioButton("Yes")
            no_btn = QRadioButton("No")
            skip_btn = QRadioButton("Skip")
            skip_btn.setChecked(True)
            
            group = QButtonGroup(self)
            group.addButton(yes_btn)
            group.addButton(no_btn)
            group.addButton(skip_btn)
            
            box_layout.addWidget(yes_btn)
            box_layout.addWidget(no_btn)
            box_layout.addWidget(skip_btn)
            group_box.setLayout(box_layout)
            
            scroll_layout.addWidget(group_box)
            self.button_groups[question] = (group, yes_btn, no_btn, skip_btn)
        
        scroll.setWidget(scroll_content)
        diagnosis_layout.addWidget(scroll)
        
        submit_btn = QPushButton("Submit Diagnosis")
        submit_btn.clicked.connect(self.collect_facts)
        diagnosis_layout.addWidget(submit_btn)
        
        diagnosis_tab.setLayout(diagnosis_layout)
        tabs.addTab(diagnosis_tab, "Diagnosis")
        
        # Rules tab (only show if authenticated)
        self.rules_tab = QWidget()
        rules_layout = QVBoxLayout()
        
        rules_info = QLabel("Authentication required to edit rules.")
        rules_layout.addWidget(rules_info)
        
        auth_btn = QPushButton("Authenticate & Edit Rules")
        auth_btn.clicked.connect(self.show_rule_editor)
        rules_layout.addWidget(auth_btn)
        
        self.rules_tab.setLayout(rules_layout)
        tabs.addTab(self.rules_tab, "Rule Management")
        
        main_layout.addWidget(tabs)
        self.setLayout(main_layout)
    
    def collect_facts(self):
        self.facts.clear()
        for question, (positive, negative) in self.questions.items():
            group, yes_btn, no_btn, skip_btn = self.button_groups[question]
            if yes_btn.isChecked():
                if positive:
                    self.facts.add(positive)
            elif no_btn.isChecked():
                if negative:
                    self.facts.add(negative)
            # Skip is the default, so no action needed
        
        matched_rules = match_rules(self.facts, self.rules)
        dialog = ResultDialog(matched_rules, self)
        dialog.exec_()
    
    def show_rule_editor(self):
        # Show login dialog first
        login_dialog = LoginDialog(self)
        if login_dialog.exec_() == QDialog.Accepted:
            # User authenticated, show rule editor
            rule_editor = RuleEditorDialog(self.rules, self)
            if rule_editor.exec_() == QDialog.Accepted:
                # Save rules if editor was accepted
                if save_rules(self.rules_file, self.rules):
                    # Reload questions based on updated rules
                    self.questions = self.extract_questions_from_rules()
                    # Reinitialize UI to reflect changes
                    self.init_ui()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ExpertSystemGUI()
    window.show()
    sys.exit(app.exec_())