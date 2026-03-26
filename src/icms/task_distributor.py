#!/usr/bin/env python3
"""
三省六部制 - 皇帝任务分发系统
规则：你只向我（中书省）发布任务，我负责拆解分发
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import List, Dict

class TaskDistributor:
    """任务分发器 - 中书省职责"""
    
    def __init__(self):
        self.base_dir = Path.home() / '.openclaw' / 'workspace' / 'sancheng-liubu'
        self.edicts_dir = self.base_dir / 'edicts'
        self.plans_dir = self.base_dir / 'plans'
        
        self.edicts_dir.mkdir(parents=True, exist_ok=True)
        self.plans_dir.mkdir(parents=True, exist_ok=True)
        
        # 部门职责定义
        self.departments = {
            'zhongshu': {
                'name': '中书省',
                'role': '决策起草',
                'keywords': ['方案', '计划', '设计', '架构'],
                'tools': ['write', 'edit', 'web_search']
            },
            'menxia': {
                'name': '门下省', 
                'role': '审核驳回',
                'keywords': ['审核', '检查', '评估', '风险'],
                'tools': ['read', 'exec']
            },
            'shangshu': {
                'name': '尚书省',
                'role': '执行统筹', 
                'keywords': ['分发', '跟踪', '汇总', '协调'],
                'tools': ['sessions_list', 'sessions_send']
            },
            'libu': {
                'name': '吏部',
                'role': '人事管理',
                'keywords': ['人员', '权限', '账号', '配置'],
                'tools': ['read', 'edit']
            },
            'hubu': {
                'name': '户部',
                'role': '资源财务',
                'keywords': ['资源', '成本', '预算', '服务器', '域名'],
                'tools': ['exec', 'read']
            },
            'libu2': {
                'name': '礼部',
                'role': '文档礼仪',
                'keywords': ['文档', '说明', 'README', '规范'],
                'tools': ['write', 'edit']
            },
            'bingbu': {
                'name': '兵部',
                'role': '安全应急',
                'keywords': ['安全', '防火墙', '扫描', '漏洞', 'SSL'],
                'tools': ['exec', 'read']
            },
            'xingbu': {
                'name': '刑部',
                'role': '审计合规',
                'keywords': ['审计', '代码审查', '合规', '规范'],
                'tools': ['read', 'exec']
            },
            'gongbu': {
                'name': '工部',
                'role': '工程实施',
                'keywords': ['部署', '安装', '配置', '实施', '运维'],
                'tools': ['exec', 'write']
            }
        }
    
    def receive_edict(self, content: str) -> Dict:
        """
        接收圣旨（你的任务）
        这是唯一入口
        """
        print("\n" + "="*60)
        print("📜 皇帝下旨")
        print("="*60)
        print(f"📝 任务内容: {content}")
        
        # 保存圣旨
        edict = {
            'id': f"edict_{datetime.now():%Y%m%d_%H%M%S}",
            'timestamp': datetime.now().isoformat(),
            'content': content,
            'status': 'received'
        }
        
        with open(self.edicts_dir / f"{edict['id']}.json", 'w') as f:
            json.dump(edict, f, ensure_ascii=False, indent=2)
        
        print(f"✅ 圣旨已接收: {edict['id']}")
        
        return edict
    
    def analyze_task(self, content: str) -> Dict:
        """
        任务分析 - 中书省核心职责
        自动识别任务类型和需要的部门
        """
        print("\n" + "="*60)
        print("📋 中书省分析任务")
        print("="*60)
        
        analysis = {
            'task_type': 'unknown',
            'complexity': 'medium',
            'required_departments': [],
            'estimated_time': 'unknown',
            'risks': []
        }
        
        content_lower = content.lower()
        
        # 任务类型识别
        if any(kw in content_lower for kw in ['部署', '安装', '上线']):
            analysis['task_type'] = 'deployment'
            analysis['required_departments'].extend(['gongbu', 'bingbu', 'hubu'])
            analysis['estimated_time'] = '2-4小时'
            analysis['risks'].append('部署风险')
            
        elif any(kw in content_lower for kw in ['开发', '编写', '实现']):
            analysis['task_type'] = 'development'
            analysis['required_departments'].extend(['gongbu', 'xingbu', 'libu2'])
            analysis['estimated_time'] = '1-3天'
            
        elif any(kw in content_lower for kw in ['审计', '检查', '审查']):
            analysis['task_type'] = 'audit'
            analysis['required_departments'].extend(['xingbu', 'menxia'])
            analysis['estimated_time'] = '4-8小时'
            
        elif any(kw in content_lower for kw in ['优化', '改进', '提升']):
            analysis['task_type'] = 'optimization'
            analysis['required_departments'].extend(['gongbu', 'hubu', 'bingbu'])
            analysis['estimated_time'] = '2-6小时'
            
        else:
            # 默认分配
            analysis['required_departments'].extend(['zhongshu', 'shangshu', 'gongbu'])
            analysis['estimated_time'] = '待评估'
        
        # 复杂度评估
        if len(analysis['required_departments']) >= 4:
            analysis['complexity'] = 'high'
        elif len(analysis['required_departments']) <= 2:
            analysis['complexity'] = 'low'
        
        print(f"📊 任务类型: {analysis['task_type']}")
        print(f"📈 复杂度: {analysis['complexity']}")
        print(f"👥 涉及部门: {', '.join(analysis['required_departments'])}")
        print(f"⏱️  预估时间: {analysis['estimated_time']}")
        
        return analysis
    
    def create_plan(self, edict: Dict, analysis: Dict) -> Dict:
        """
        制定执行计划
        """
        print("\n" + "="*60)
        print("📋 中书省制定方案")
        print("="*60)
        
        plan = {
            'edict_id': edict['id'],
            'created_at': datetime.now().isoformat(),
            'steps': [],
            'department_tasks': {},
            'workflow': []
        }
        
        # 根据任务类型制定步骤
        if analysis['task_type'] == 'deployment':
            plan['steps'] = [
                '1. 资源评估 (户部)',
                '2. 环境准备 (工部)', 
                '3. 安全扫描 (兵部)',
                '4. 部署实施 (工部)',
                '5. 验收测试 (门下省)'
            ]
            plan['department_tasks'] = {
                'hubu': '评估资源需求和成本',
                'bingbu': '进行安全风险评估',
                'gongbu': '执行部署和配置',
                'menxia': '审核部署结果'
            }
            plan['workflow'] = ['hubu', 'bingbu', 'gongbu', 'menxia']
            
        elif analysis['task_type'] == 'development':
            plan['steps'] = [
                '1. 需求分析 (中书省)',
                '2. 架构设计 (中书省)',
                '3. 代码开发 (工部)',
                '4. 代码审查 (刑部)',
                '5. 文档编写 (礼部)',
                '6. 验收 (门下省)'
            ]
            plan['department_tasks'] = {
                'zhongshu': '制定技术方案',
                'gongbu': '实现代码开发',
                'xingbu': '进行代码审计',
                'libu2': '编写技术文档',
                'menxia': '最终验收'
            }
            plan['workflow'] = ['zhongshu', 'gongbu', 'xingbu', 'libu2', 'menxia']
            
        elif analysis['task_type'] == 'audit':
            plan['steps'] = [
                '1. 制定审计计划 (中书省)',
                '2. 代码审计 (刑部)',
                '3. 安全检查 (兵部)',
                '4. 合规审查 (门下省)',
                '5. 生成报告 (礼部)'
            ]
            plan['department_tasks'] = {
                'zhongshu': '制定审计范围',
                'xingbu': '执行代码审计',
                'bingbu': '进行安全审计',
                'menxia': '合规性审查',
                'libu2': '生成审计报告'
            }
            plan['workflow'] = ['zhongshu', 'xingbu', 'bingbu', 'menxia', 'libu2']
        
        else:
            # 通用流程
            plan['steps'] = [
                '1. 方案制定 (中书省)',
                '2. 任务分发 (尚书省)',
                '3. 执行实施 (六部)',
                '4. 结果审核 (门下省)',
                '5. 汇总汇报 (尚书省)'
            ]
            plan['department_tasks'] = {
                'zhongshu': '制定执行方案',
                'shangshu': '分发和跟踪任务',
                'menxia': '审核执行结果'
            }
            plan['workflow'] = ['zhongshu', 'shangshu', 'menxia']
        
        print("📋 执行步骤:")
        for step in plan['steps']:
            print(f"   {step}")
        
        print("\n👥 部门分工:")
        for dept, task in plan['department_tasks'].items():
            dept_info = self.departments.get(dept, {})
            print(f"   【{dept_info.get('name', dept)}】{task}")
        
        # 保存方案
        plan_file = self.plans_dir / f"plan_{edict['id']}.json"
        with open(plan_file, 'w') as f:
            json.dump(plan, f, ensure_ascii=False, indent=2)
        
        print(f"\n✅ 方案已保存: {plan_file.name}")
        
        return plan
    
    def dispatch(self, edict: Dict, plan: Dict) -> Dict:
        """
        分发任务 - 尚书省职责
        """
        print("\n" + "="*60)
        print("📤 尚书省分发任务")
        print("="*60)
        
        dispatch_result = {
            'edict_id': edict['id'],
            'dispatched_at': datetime.now().isoformat(),
            'tasks': []
        }
        
        for dept_id in plan.get('workflow', []):
            dept_info = self.departments.get(dept_id, {})
            task_desc = plan['department_tasks'].get(dept_id, '执行任务')
            
            task = {
                'department': dept_id,
                'department_name': dept_info.get('name', dept_id),
                'task': task_desc,
                'tools': dept_info.get('tools', []),
                'status': 'dispatched',
                'deadline': '待设定'
            }
            
            dispatch_result['tasks'].append(task)
            
            print(f"✅ 已分发: 【{task['department_name']}】{task_desc}")
            print(f"   可用工具: {', '.join(task['tools'])}")
        
        return dispatch_result
    
    def process_edict(self, content: str) -> Dict:
        """
        完整的圣旨处理流程
        这是唯一入口 - 你只需调用这个函数
        """
        # 1. 接收圣旨
        edict = self.receive_edict(content)
        
        # 2. 分析任务
        analysis = self.analyze_task(content)
        
        # 3. 制定方案
        plan = self.create_plan(edict, analysis)
        
        # 4. 分发任务
        dispatch = self.dispatch(edict, plan)
        
        # 5. 生成汇报
        report = self.generate_report(edict, analysis, plan, dispatch)
        
        return report
    
    def generate_report(self, edict: Dict, analysis: Dict, plan: Dict, dispatch: Dict) -> Dict:
        """
        生成执行报告
        """
        print("\n" + "="*60)
        print("📊 执行方案汇总")
        print("="*60)
        
        report = {
            'edict_id': edict['id'],
            'content': edict['content'],
            'analysis': analysis,
            'plan': plan,
            'dispatch': dispatch,
            'next_action': '等待皇帝批准执行'
        }
        
        print(f"\n📜 圣旨: {edict['content']}")
        print(f"📊 类型: {analysis['task_type']} | 复杂度: {analysis['complexity']}")
        print(f"👥 涉及部门: {len(dispatch['tasks'])} 个")
        print(f"⏱️  预估时间: {analysis['estimated_time']}")
        print(f"\n✅ 方案已制定完毕")
        print("📝 请皇帝审阅，批准后我将开始执行")
        
        return report

def main():
    """演示"""
    distributor = TaskDistributor()
    
    # 模拟皇帝下旨
    test_tasks = [
        "部署 SwitchDebugger 在线演示版",
        "审计 openclaw-icms 代码安全性",
        "优化系统内存使用"
    ]
    
    for task in test_tasks:
        print("\n" + "🐉"*30)
        report = distributor.process_edict(task)
        input("\n按 Enter 查看下一个任务...")

if __name__ == '__main__':
    main()
