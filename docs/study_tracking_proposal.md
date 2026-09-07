# 学生学习跟踪功能设计方案（完整版）

## 一、背景与现状分析

### 1.1 应用定位
- **目标用户**：课外辅导机构教师
- **服务对象**：报名培训的学生（非学校班级制）
- **核心场景**：按课程记录跟踪每个学生每次课的 learning situation

### 1.2 现有数据模型分析

| 表名 | 已有字段 | 缺失功能 |
|------|---------|---------|
| `Student` | name, grade, enrollment_status, student_type | 无学习跟踪字段 |
| `CourseRecord` | subject, date, teacher, content, homework, notes | 无学生维度统计 |
| `RecordStudent` | attendance, homework_status(空), study_status(空) | 两字段存在但未实现 |
| `ExamRecord` + `StudentScore` | score, rank, grade_rank, class_rank | 已有成绩模块 |

### 1.3 关键发现
1. `homework_status` 和 `study_status` 字段存在于模型但完全未实现
2. 教师无法记录学生在课堂上的具体学习困难
3. 没有知识点/题型薄弱的跟踪机制
4. 缺少问题解决进度追踪能力

---

## 二、新增功能：学习问题跟踪系统

### 2.1 核心概念

```
知识点/题型薄弱点 (LearningIssue)
    ├── 发现时间：某节课上记录
    ├── 问题类型：知识点 / 题型 / 学习习惯
    ├── 具体问题：如"二次函数最值求解"
    ├── 严重程度：强 / 中 / 弱
    ├── 当前状态：待跟进 / 跟进中 / 已掌握
    └── 进度更新：后续课堂中教师可更新状态和备注
```

### 2.2 数据模型设计

#### 新建表：learning_issues（学习问题跟踪表）

```python
class LearningIssue(Base):
    """学生学习问题/薄弱点跟踪表"""
    __tablename__ = 'learning_issues'
    
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('students.id', ondelete='CASCADE'))
    course_record_id = Column(Integer, ForeignKey('course_records.id'), nullable=True)  # 可选，关联到具体课程
    
    # 问题分类
    issue_type = Column(String, nullable=False)  # 知识点 / 题型 / 学习习惯
    issue_category = Column(String)  # 细分类别，如数学-函数/语文-阅读理解
    
    # 问题内容
    issue_content = Column(String, nullable=False)  # 具体问题描述
    
    # 严重程度
    severity = Column(String, default='中')  # 强 / 中 / 弱
    
    # 状态管理
    status = Column(String, default='待跟进')  # 待跟进 / 跟进中 / 已掌握 / 需重新评估
    
    # 时间记录
    created_at = Column(Date, default=datetime.now().date)  # 问题发现时间
    last_updated_at = Column(Date)  # 最后更新时间
    resolved_at = Column(Date)  # 问题解决时间
    
    # 跟进记录
    follow_up_notes = Column(Text)  # 跟进备注（多条记录用换行分隔）
    
    # 关联关系
    student = relationship('Student', backref='learning_issues')
    course_record = relationship('CourseRecord', backref='learning_issues')
```

#### RecordStudent 扩展说明

原表中 `homework_status` 和 `study_status` 字段保留，补充实现：

| 字段 | 选项值 | 用途 |
|------|--------|------|
| homework_status | 已完成/未完成/迟交/无作业 | 本次课作业完成情况 |
| study_status | 优秀/良好/一般/需改进 | 本次课整体学习状态 |

---

## 三、功能模块详细设计

### 3.1 问题录入模块

#### 位置：课程记录表单 (`record_form.html`)

在现有的"出勤"下拉框旁边，新增**学习问题记录**区域：

```html
<!-- 每位学生卡片中新增 -->
<div class="student-issue-section mt-2">
    <label class="form-label small text-muted">学习问题跟踪：</label>
    
    <!-- 问题类型 -->
    <select class="form-select form-select-sm d-inline-block" style="width:120px;"
            name="issue_type_{{ student.id }}">
        <option value="">不记录</option>
        <option value="知识点">知识点</option>
        <option value="题型">题型</option>
        <option value="学习习惯">学习习惯</option>
    </select>
    
    <!-- 具体问题 -->
    <input type="text" class="form-control form-control-sm d-inline-block" style="width:200px;"
           name="issue_content_{{ student.id }}"
           placeholder="如：二次函数最值求解">
    
    <!-- 严重程度 -->
    <select class="form-select form-select-sm d-inline-block" style="width:80px;"
            name="issue_severity_{{ student.id }}">
        <option value="">-</option>
        <option value="强">强</option>
        <option value="中">中</option>
        <option value="弱">弱</option>
    </select>
</div>
```

#### 后端处理 (`app.py`)

在 `add_record()` 和 `edit_record()` 中：

```python
# 处理学习问题
for student_id in student_ids:
    # ... 原有出勤逻辑 ...
    
    # 新增加载学习问题
    issue_type = request.form.get(f'issue_type_{student_id}', '').strip()
    issue_content = request.form.get(f'issue_content_{student_id}', '').strip()
    issue_severity = request.form.get(f'issue_severity_{student_id}', '').strip()
    
    if issue_type and issue_content:
        learning_issue = LearningIssue(
            student_id=student_id,
            course_record_id=new_record.id,
            issue_type=issue_type,
            issue_content=issue_content,
            severity=issue_severity or '中',
            status='待跟进',
            created_at=record_date
        )
        db_session.add(learning_issue)
```

---

### 3.2 学生学习档案页增强 (`/tracking/<student_id>`)

#### 页面布局（新增"学习问题"区块）

```
┌─────────────────────────────────────────────────────┐
│  张三  │  五年级  │  应届  │  在学                     │
├─────────────────────────────────────────────────────┤
│  📊 学习概览                                         │
│  ┌──────┬──────┬──────┬──────┬──────┐               │
│  │总课时│出勤率│作业率│问题数│已解决│       │
│  │  45节│  92% │  87% │  8个 │  6个 │       │
│  └──────┴──────┴──────┴──────┴──────┘               │
├─────────────────────────────────────────────────────┤
│  📈 学习趋势图                                       │
│  [出勤/作业/学习状态趋势折线图]                      │
├─────────────────────────────────────────────────────┤
│  ⚠️ 学习问题跟踪 (当前8个，待跟进2个)                 │
│  ┌────────────────────────────────────────────────┐ │
│  │ 问题类型 │ 具体内容      │ 严重度 │ 状态    │操作│ │
│  ├────────────────────────────────────────────────┤ │
│  │ 知识点   │ 二次函数最值  │  强   │ 待跟进 │更新│ │
│  │ 题型     │ 应用题理解    │  中   │ 跟进中 │查看│ │
│  │ 知识点   │ 分数运算      │  弱   │ 已掌握 │  - │ │
│  │ ...                                           │ │
│  └────────────────────────────────────────────────┘ │
│  [查看全部问题记录]                                  │
├─────────────────────────────────────────────────────┤
│  📝 最近课程记录                                     │
├─────────────────────────────────────────────────────┤
│  📝 考试成绩记录                                     │
└─────────────────────────────────────────────────────┘
```

---

### 3.3 问题跟踪专用页面 (`/tracking/issues`)

#### 功能目标
- 集中管理所有待跟进的学习问题
- 按学生、科目、时间范围筛选
- 批量更新问题状态
- 导出问题报告

#### 页面布局

```
┌─────────────────────────────────────────────────────┐
│  学习问题跟踪管理                                     │
├─────────────────────────────────────────────────────┤
│  [筛选条件]                                          │
│  学生: [下拉选择全部/指定学生]                        │
│  科目: [下拉选择全部/数学/英语...]                    │
│  状态: [待跟进(3)] [跟进中(2)] [已掌握(15)]          │
│  时间范围: [开始日期] ~ [结束日期]                   │
│  [查询] [重置]                                       │
├─────────────────────────────────────────────────────┤
│  统计摘要                                            │
│  总问题数: 20  │  待跟进: 3  │  跟进中: 2  │ 已解决: 15│
├─────────────────────────────────────────────────────┤
│  问题列表                                            │
│  ┌────┬──────┬──────────┬──────┬──────┬─────────┐  │
│  │学生│科目  │问题内容  │严重度│状态  │最后更新 │  │
│  ├────┼──────┼──────────┼──────┼──────┼─────────┤  │
│  │张三│数学  │二次函数  │  强  │待跟进│10/01    │  │
│  │李四│英语  │语法结构  │  中  │跟进中│09/28    │  │
│  │... │...   │...       │ ...  │ ...  │...      │  │
│  └────┴──────┴──────────┴──────┴──────┴─────────┘  │
│  [批量操作: 标记已掌握] [导出报告]                    │
└─────────────────────────────────────────────────────┘
```

---

### 3.4 问题进度更新功能

#### 方式一：从学生档案页直接更新

点击问题行的"更新"按钮，弹出模态框：

```
┌─────────────────────────────┐
│  更新学习问题进度             │
├─────────────────────────────┤
│  问题：二次函数最值求解       │
│  当前状态：待跟进             │
│                             │
│  更新状态：[下拉选择]         │
│  □ 待跟进 □ 跟进中           │
│  □ 已掌握 □ 需重新评估        │
│                             │
│  跟进备注：                  │
│  ┌─────────────────────────┐│
│  │ 学生在本节课掌握了...    ││
│  └─────────────────────────┘│
│                             │
│  [取消] [保存更新]           │
└─────────────────────────────┘
```

#### 方式二：在课程记录编辑时追加跟进

教师在编辑某条课程记录时，可以：
1. 查看该学生历史遗留问题
2. 在当前课程的备注中补充跟进情况
3. 一键更新相关问题的状态

```python
# 在 record_form.html 新增"该学生历史问题"面板
<div class="card mb-3">
    <div class="card-header">该生历史学习问题</div>
    <div class="card-body">
        {% for issue in student_issues %}
        <div class="issue-item border-bottom pb-2 mb-2">
            <span class="badge bg-{{ issue.severity }}">{{ issue.severity }}</span>
            <strong>{{ issue.issue_type }}:</strong> {{ issue.issue_content }}
            <span class="float-end">
                状态: {{ issue.status }}
                <a href="#" data-issue-id="{{ issue.id }}" class="btn btn-sm btn-link">标记进展</a>
            </span>
        </div>
        {% endfor %}
    </div>
</div>
```

---

## 四、数据库变更方案

### 4.1 新建表 `learning_issues`

```python
# 添加到 models.py
class LearningIssue(Base):
    """学生学习问题/薄弱点跟踪表"""
    __tablename__ = 'learning_issues'
    
    id = Column(Integer, primary_key=True)
    student_id = Column(Integer, ForeignKey('students.id', ondelete='CASCADE'))
    course_record_id = Column(Integer, ForeignKey('course_records.id'), nullable=True)
    
    issue_type = Column(String, nullable=False)  # 知识点/题型/学习习惯
    issue_category = Column(String)  # 细分类别
    issue_content = Column(String, nullable=False)
    severity = Column(String, default='中')  # 强/中/弱
    
    status = Column(String, default='待跟进')  # 待跟进/跟进中/已掌握/需重新评估
    created_at = Column(Date, default=datetime.now().date)
    last_updated_at = Column(Date)
    resolved_at = Column(Date)
    
    follow_up_notes = Column(Text)  # 跟进备注
    
    student = relationship('Student', backref='learning_issues')
    course_record = relationship('CourseRecord', backref='learning_issues')
```

### 4.2 无需修改现有表

- `RecordStudent` 的 `homework_status` 和 `study_status` 保留原字段定义
- 仅补充表单录入逻辑即可

---

## 五、路由设计

| 路由 | 方法 | 功能 |
|------|------|------|
| `/tracking/<int:student_id>` | GET | 学生学习档案页 |
| `/tracking/issues` | GET | 学习问题跟踪列表 |
| `/tracking/issues/add` | GET/POST | 独立问题录入页面 |
| `/tracking/issues/update` | POST | 更新问题状态 |
| `/tracking/issues/export` | GET | 导出问题报告（CSV/PDF） |

| `/api/tracking/<int:student_id>/issues` | GET | API返回学生问题列表(JSON) |
| `/api/tracking/<int:student_id>/progress` | GET | API返回学习进度数据(JSON) |

---

## 六、实施计划

### Phase 1: 基础数据层（预计 40 分钟）
- [ ] 在 `models.py` 添加 `LearningIssue` 类
- [ ] 创建数据库迁移脚本（自动生成表）
- [ ] 为 `RecordStudent` 补充 homework_status/study_status 录入逻辑
- [ ] 修改 `record_form.html` 增加问题录入表单
- [ ] 修改 `app.py` add_record/edit_record 处理新问题字段

### Phase 2: 学生档案页（预计 50 分钟）
- [ ] 创建 `templates/tracking/student.html`
- [ ] 实现学习概览统计计算
- [ ] 集成 Chart.js 图表
- [ ] 实现问题列表展示
- [ ] 添加问题更新模态框

### Phase 3: 问题跟踪管理页（预计 40 分钟）
- [ ] 创建 `templates/tracking/issues.html`
- [ ] 实现筛选和搜索功能
- [ ] 实现批量状态更新
- [ ] 实现 CSV/Excel 导出

### Phase 4: 导航集成（预计 10 分钟）
- [ ] 在学生列表增加"学习档案"按钮
- [ ] 在导航栏添加"学习跟踪"入口
- [ ] 实现历史记录查看（在课程编辑时显示）

### Phase 5: 独立问题录入（预计 20 分钟）
- [ ] 创建 `/tracking/issues/add` 页面
- [ ] 实现快速学生搜索和常见问题推荐

### Phase 6: 报告导出增强（预计 25 分钟）
- [ ] 实现 Excel (.xlsx) 导出功能（使用 openpyxl 库）
- [ ] 实现 PDF 导出功能（使用 reportlab 或 weasyprint）
- [ ] 添加导出筛选条件（时间范围、问题状态、科目等）
- [ ] 导出时提供两种格式选项：
  - **标准版**：教师完整版，包含所有问题记录、详细进度、教师备注
  - **家长简化版**：仅展示出勤率、作业完成率、当前待跟进问题、进步建议

---

## 七、界面原型示意

### 7.1 课程记录表单 - 学生学习问题区域

```
┌─────────────────────────────────────────────┐
│ 参与学生                                     │
├─────────────────────────────────────────────┤
│  ☑ 张三 (五年级)                             │
│  出勤: [出席 ▼]  作业: [已完成 ▼]  状态: [良好▼] │
│  ┌─────────────────────────────────────┐   │
│  │ 学习问题跟踪:                        │   │
│  │ 类型: [知识点 ▼] 内容: [___________] │   │
│  │ 严重度: [中 ▼]   [+ 添加另一个问题]  │   │
│  └─────────────────────────────────────┘   │
├─────────────────────────────────────────────┤
│  ☑ 李四 (五年级)                             │
│  出勤: [出席 ▼]  作业: [- ▼]      状态: [- ▼] │
│  ┌─────────────────────────────────────┐   │
│  │ 学习问题跟踪:                        │   │
│  │ 类型: [不记录 ▼]                     │   │
│  └─────────────────────────────────────┘   │
└─────────────────────────────────────────────┘
```

### 7.2 学生档案页 - 问题跟踪区域

```
┌─────────────────────────────────────────────┐
│ ⚠️ 学习问题跟踪 (共8个，待跟进2个)            │
├─────────────────────────────────────────────┤
│                                             │
│  [待跟进] [跟进中] [已掌握] [全部]           │
│  ─────────────────────────────────────      │
│                                             │
│  ● 二次函数最值求解        [强][待跟进]      │
│    发现于: 2024-10-01  数学课                │
│    [查看详情] [标记进展]                     │
│                                             │
│  ○ 应用题理解            [中][跟进中]        │
│    发现于: 2024-09-24  数学课                │
│    最新跟进: 2024-10-08 "学生有所进步"       │
│    [查看详情] [标记进展]                     │
│                                             │
│  ✓ 分数运算              [弱][已掌握]        │
│    发现于: 2024-09-10  数学课                │
│    解决于: 2024-09-25                        │
│    [查看详情]                               │
│                                             │
│  [查看全部问题记录 >]                        │
│                                             │
└─────────────────────────────────────────────┘
```

### 7.3 问题详情/更新弹窗

```
┌─────────────────────────────────────────────┐
│ 问题详情与进度更新                          │
├─────────────────────────────────────────────┤
│                                             │
│  基本信息                                    │
│  类型: 知识点 / 内容: 二次函数最值求解       │
│  严重度: ●●●○○○ (强)                         │
│  发现时间: 2024-10-01                        │
│  关联课程: #125 数学课                       │
│                                             │
│  进度跟踪记录                                │
│  ─────────────────────────────────         │
│  📅 2024-10-01  发现并记录                   │
│     状态: 待跟进                            │
│                                             │
│  📅 2024-10-08  第二次课程跟进               │
│     状态: 跟进中                            │
│     备注: 学生能做简单题，复杂变式仍困难     │
│                                             │
│  更新状态                                    │
│  ─────────────────────────────────         │
│  当前状态: [跟进中 ▼]                        │
│                                             │
│  添加跟进备注:                              │
│  ┌─────────────────────────────────────┐   │
│  │                                     │   │
│  │                                     │   │
│  └─────────────────────────────────────┘   │
│                                             │
│  [取消] [保存跟进记录]                       │
└─────────────────────────────────────────────┘
```

---

### 独立问题录入页面设计

#### 入口位置

在**学生管理列表页** (`/students`) 的操作列增加"记录问题"按钮，或在学习跟踪导航入口新增"问题录入"子菜单。

#### 页面布局 `/tracking/issues/add`

```
┌─────────────────────────────────────────────┐
│  快速录入学习问题                            │
├─────────────────────────────────────────────┤
│                                             │
│  选择学生: [张三 ▼]                          │
│  （支持搜索学生姓名）                         │
│                                             │
│  ─────────────────────────────────────      │
│  问题信息                                    │
│                                             │
│  问题类型:                                   │
│  ○ 知识点  ○ 题型  ○ 学习习惯  ○ 其他问题   │
│                                             │
│  具体问题描述:                               │
│  ┌─────────────────────────────────────┐   │
│  │ 如：二次函数最值求解理解困难         │   │
│  └─────────────────────────────────────┘   │
│                                             │
│  严重程度: [●●●○○○ 强]                      │
│  (滑块或星级评分)                            │
│                                             │
│  关联课程记录 (可选):                        │
│  [最近10次课程下拉选择]                     │
│  或留空表示独立记录                          │
│                                             │
│  备注说明 (可选):                            │
│  ┌─────────────────────────────────────┐   │
│  │                                     │   │
│  └─────────────────────────────────────┘   │
│                                             │
│  [保存并继续录入]  [取消]                    │
│                                             │
└─────────────────────────────────────────────┘
```

#### 功能特点

1. **快速选择学生**：搜索下拉框，支持输入姓名模糊搜索
2. **预填常见问题**：点击"从历史记录参考"按钮，显示该学生历史同类问题
3. **批量录入**：勾选"同时为选中学生添加相同问题"，可一次性为多名学生录入
4. **完成后跳转**：保存后自动跳转到该学生的**学习档案页**，方便立即查看效果

---

### 进度更新位置说明

#### 方案一：在学生档案页更新（推荐）

**页面**：`/tracking/<student_id>`

在学习问题列表中，每个问题行右侧有 **[更新进度]** 按钮，点击弹出模态框：

```
┌─────────────────────────────────────────┐
│  更新问题进度                           │
├─────────────────────────────────────────┤
│  问题：二次函数最值求解                  │
│  状态：[待跟进 → 跟进中 → 已掌握]       │
│                                         │
│  本次进展记录：                         │
│  ┌───────────────────────────────────┐ │
│  │ 学生在本节课掌握了简单题型，      │ │
│  │ 但复杂变式仍需要辅导...           │ │
│  └───────────────────────────────────┘ │
│                                         │
│  关联最新课程： #127 (2024-10-15)      │
│                                         │
│  [取消] [保存跟进记录]                  │
└─────────────────────────────────────────┘
```

**优势**：一站式查看学生学习全貌，教师决策效率高。

#### 方案二：在课程记录编辑时追加

**页面**：`/records/edit/<record_id>`

在编辑某条课程记录时，系统自动显示该课程参与学生的**历史遗留问题**：

```html
<!-- 在 record_form.html 新增区域 -->
<div class="card mb-3 border-warning">
    <div class="card-header bg-warning text-dark">
        <i class="fas fa-exclamation-triangle"></i> 该生有待跟进的学习问题
    </div>
    <div class="card-body">
        {% for issue in student_issues %}
        <div class="issue-item p-2 mb-2 border rounded">
            <span class="badge bg-{{ issue.severity_class }}">{{ issue.severity }}</span>
            <strong>{{ issue.issue_type }}:</strong> {{ issue.issue_content }}
            <span class="float-end text-muted small">{{ issue.status }}</span>
            
            <div class="mt-1">
                <input type="checkbox" name="update_issue_{{ issue.id }}" 
                       id="update_issue_{{ issue.id }}">
                <label for="update_issue_{{ issue.id }}">
                    本节课已关注此问题
                </label>
            </div>
        </div>
        {% endfor %}
    </div>
</div>
```

教师在录入本次课程时，可勾选相关问题的跟进情况，系统自动生成跟进记录。

**优势**：不增加额外操作步骤，在自然工作流中完成进度更新。

---

### 报告导出 - 家长简化视图选项

导出学生学习问题报告时，提供两种格式选项：

| 选项 | 内容 |
|------|------|
| **标准版** | 完整报告，包含所有问题记录、详细进度、教师备注 |
| **家长简化版** | 仅展示家长关心的核心信息：出勤率、作业完成率、当前待跟进问题列表、进步建议 |

**家长简化版报告结构示例**：
```
┌──────────────────────────────────────┐
│  张三同学 · 数学学习跟踪报告         │
│  时间范围：2024年9月-10月           │
├──────────────────────────────────────┤
│                                      │
│  📊 学习概况                         │
│  出勤率：92% ████████░░ 优秀          │
│  作业完成：87% ████████░ 良好         │
│                                      │
│  ⚠️ 待关注问题（2个）                │
│  ──────────────────────────────      │
│  ● 二次函数最值求解 [跟进中]          │
│    老师：学生能做简单题，复杂变式仍困难│
│                                      │
│  ● 应用题理解 [跟进中]                │
│    老师：阅读审题能力有待提升         │
│                                      │
│  ✅ 已解决问题（6个）                │
│  （详见完整版报告）                   │
│                                      │
│  💡 老师建议：加强变式题练习          │
│                                      │
└──────────────────────────────────────┘
```

**导出方式**：在导出页面的筛选项区域增加复选框「同时生成家长简化版报告」

---

### 问题更新接口说明

| API | 方法 | 功能 |
|-----|------|------|
| `/tracking/issues/<int:issue_id>/update` | POST | 更新问题状态和备注 |
| `/tracking/issues/batch-update` | POST | 批量更新问题状态 |
| `/tracking/issues/<int:issue_id>/detail` | GET | 获取问题详情（JSON） |
| `/tracking/issues/student/<int:student_id>/recent` | GET | 获取学生最近问题（JSON） |
| `/tracking/export` | GET | 导出学生报告 |

**请求示例：**

```json
// 更新单个问题
POST /tracking/issues/123/update
{
  "status": "跟进中",
  "notes": "学生在本节课掌握了简单题型，复杂变式仍需练习"
}

// 批量更新
POST /tracking/issues/batch-update
{
  "issue_ids": [123, 124, 125],
  "status": "已掌握"
}
```

---

## 八、关键技术点

### 8.1 统计查询优化

```python
# 学生问题统计
def get_student_problem_stats(db_session, student_id):
    """获取学生学习问题统计"""
    total = db_session.query(LearningIssue).filter_by(student_id=student_id).count()
    pending = db_session.query(LearningIssue).filter_by(
        student_id=student_id, status='待跟进'
    ).count()
    active = db_session.query(LearningIssue).filter_by(
        student_id=student_id, status='跟进中'
    ).count()
    resolved = db_session.query(LearningIssue).filter_by(
        student_id=student_id, status='已掌握'
    ).count()
    return {
        'total': total,
        'pending': pending,
        'active': active,
        'resolved': resolved,
        'resolve_rate': round(resolved / total * 100, 1) if total > 0 else 0
    }
```

### 8.2 问题推荐输入

在表单中使用 AJAX 自动补全常用知识点/题型，减少教师录入成本：

```javascript
// 常见问题建议列表
const commonIssues = {
    '知识点': ['二次函数最值', '方程求解', '几何证明', '分数运算', '代数式化简'],
    '题型': ['应用题', '选择题', '计算题', '证明题', '阅读理解'],
    '学习习惯': ['粗心大意', '审题不清', '计算错误', '时间管理']
};
```

---

## 九、审批确认项

请确认以下要点后开始实施：

### 9.1 问题分类体系（已审批 ✅）
- **问题类型**：知识点 / 题型 / 学习习惯 / **其他问题**
- **严重程度**：强 / 中 / 弱
- **状态流转**：待跟进 → 跟进中 → 已掌握

### 9.2 录入时机
- 方案A：仅在创建/编辑课程记录时录入问题
- 方案B：同时支持独立的问题录入入口（可从学生档案直接添加）
- 推荐：方案B（更灵活）

### 9.3 报告导出
- 是否需要导出学生学习问题报告？
- 格式：CSV / Excel / PDF

### 9.2 录入方式（已审批 ✅）
- **课程记录表单**：在添加/编辑课程时，为每位学生单独录入问题
- **独立问题录入入口**：新增独立页面 `/tracking/issues/add`，可快速为指定学生添加问题（无需关联具体课程）

### 9.3 视图权限（已审批 ✅）
- **教师端**：完整功能，包括问题录入、进度更新、批量管理
- **导出报告时可选"家长简化视图"**：导出的Excel/PDF报告中仅展示家长关心的信息（出勤率、作业完成率、当前待跟进问题），不展示详细问题记录和管理操作按钮

### 9.4 报告导出（已审批 ✅）
- **CSV 格式**：用于Excel编辑
- **PDF 格式**：用于打印和存档
- 支持按学生、时间范围、问题状态筛选后导出

### 9.5 权限控制（已确认 ✅）
- 无需新增家长账号体系
- 导出报告时可选择"家长简化版"格式供打印或发送

---

*方案版本: v2.0*
*更新日期: 2025-01-*
