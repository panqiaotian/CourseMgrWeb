#!/usr/bin/env python3
"""更新 record_form.html 以支持历史学习问题加载（备用脚本）"""

# 读取模板文件
with open('/Users/mycore/Projects/CourseMgrWeb/templates/record_form.html', 'r', encoding='utf-8') as f:
    content = f.read()

# 定义新的学习问题跟踪 HTML（带历史数据加载）
new_issue_html_first = '''                                                <!-- 学习问题跟踪 -->
                                                <div class="issue-tracking mt-2 p-2 bg-light rounded small" id="issues-container-{{ student.id }}">
                                                    {% if student.issues and student.issues|length > 0 %}
                                                        {% for issue in student.issues %}
                                                        <div class="issue-entry mb-2" data-issue-index="{{ loop.index0 }}">
                                                            <div class="d-flex align-items-center gap-1">
                                                                <select name="issue_type_{{ student.id }}_{{ loop.index0 }}" class="form-select form-select-sm" style="width:110px;">
                                                                    <option value="" {% if not issue.type %}selected{% endif %}>不记录</option>
                                                                    <option value="知识点" {% if issue.type == '知识点' %}selected{% endif %}>知识点</option>
                                                                    <option value="题型" {% if issue.type == '题型' %}selected{% endif %}>题型</option>
                                                                    <option value="学习习惯" {% if issue.type == '学习习惯' %}selected{% endif %}>学习习惯</option>
                                                                    <option value="其他问题" {% if issue.type == '其他问题' %}selected{% endif %}>其他问题</option>
                                                                </select>
                                                                <input type="text" name="issue_content_{{ student.id }}_{{ loop.index0 }}" 
                                                                       class="form-control form-control-sm" 
                                                                       value="{{ issue.content }}"
                                                                       placeholder="具体问题..." style="width:150px;">
                                                                <select name="issue_severity_{{ student.id }}_{{ loop.index0 }}" class="form-select form-select-sm" style="width:60px;">
                                                                    <option value="" {% if not issue.severity %}selected{% endif %}>-</option>
                                                                    <option value="强" {% if issue.severity == '强' %}selected{% endif %}>强</option>
                                                                    <option value="中" {% if issue.severity == '中' %}selected{% endif %}>中</option>
                                                                    <option value="弱" {% if issue.severity == '弱' %}selected{% endif %}>弱</option>
                                                                </select>
                                                                <button type="button" class="btn btn-sm btn-outline-danger btn-remove-issue" onclick="window.removeIssue('{{ student.id }}', {{ loop.index0 }})">
                                                                    <i class="fas fa-times"></i>
                                                                </button>
                                                            </div>
                                                        </div>
                                                        {% endfor %}
                                                    {% else %}
                                                        <div class="issue-entry mb-2" data-issue-index="0">
                                                            <div class="d-flex align-items-center gap-1">
                                                                <select name="issue_type_{{ student.id }}_0" class="form-select form-select-sm" style="width:110px;">
                                                                    <option value="">不记录</option>
                                                                    <option value="知识点">知识点</option>
                                                                    <option value="题型">题型</option>
                                                                    <option value="学习习惯">学习习惯</option>
                                                                    <option value="其他问题">其他问题</option>
                                                                </select>
                                                                <input type="text" name="issue_content_{{ student.id }}_0" 
                                                                       class="form-control form-control-sm" 
                                                                       placeholder="具体问题..." style="width:150px;">
                                                                <select name="issue_severity_{{ student.id }}_0" class="form-select form-select-sm" style="width:60px;">
                                                                    <option value="">-</option>
                                                                    <option value="强">强</option>
                                                                    <option value="中">中</option>
                                                                    <option value="弱">弱</option>
                                                                </select>
                                                                <button type="button" class="btn btn-sm btn-outline-danger btn-remove-issue" onclick="window.removeIssue('{{ student.id }}', 0)">
                                                                    <i class="fas fa-times"></i>
                                                                </button>
                                                            </div>
                                                        </div>
                                                    {% endif %}
                                                    <button type="button" class="btn btn-sm btn-outline-primary" onclick="window.addIssue('{{ student.id }}')">
                                                        <i class="fas fa-plus"></i> 添加问题
                                                    </button>
                                                </div>