from flask import current_app
from models import db, Admin, Department, Position, Member, ChangeRecord
from datetime import datetime

def init_db():
    db.create_all()
    
    if not Admin.query.filter_by(username='admin').first():
        admin = Admin(username='admin')
        admin.set_password('admin123')
        db.session.add(admin)
        db.session.commit()

def add_department(name, description=None):
    department = Department(name=name, description=description)
    db.session.add(department)
    db.session.commit()
    return department

def update_department(department_id, name=None, description=None):
    department = Department.query.get(department_id)
    if department:
        if name:
            department.name = name
        if description is not None:
            department.description = description
        db.session.commit()
    return department

def delete_department(department_id):
    department = Department.query.get(department_id)
    if department:
        if department.members:
            return False
        db.session.delete(department)
        db.session.commit()
        return True
    return False

def add_position(title, description=None):
    position = Position(title=title, description=description)
    db.session.add(position)
    db.session.commit()
    return position

def update_position(position_id, title=None, description=None):
    position = Position.query.get(position_id)
    if position:
        if title:
            position.title = title
        if description is not None:
            position.description = description
        db.session.commit()
    return position

def delete_position(position_id):
    position = Position.query.get(position_id)
    if position:
        if position.members:
            return False
        db.session.delete(position)
        db.session.commit()
        return True
    return False

def add_member(name, student_id, department_id, position_id, phone=None, email=None, photo=None):
    member = Member(
        name=name,
        student_id=student_id,
        department_id=department_id,
        position_id=position_id,
        phone=phone,
        email=email,
        photo=photo
    )
    db.session.add(member)
    db.session.commit()
    
    record = ChangeRecord(
        member_id=member.id,
        change_type='入职',
        new_department_id=department_id,
        new_position_id=position_id,
        reason='新成员入职'
    )
    db.session.add(record)
    db.session.commit()
    
    return member

def update_member(member_id, **kwargs):
    member = Member.query.get(member_id)
    if member:
        old_department_id = member.department_id
        old_position_id = member.position_id
        
        for key, value in kwargs.items():
            if hasattr(member, key) and value is not None:
                setattr(member, key, value)
        
        member.updated_at = datetime.utcnow()
        db.session.commit()
        
        if 'department_id' in kwargs and kwargs['department_id'] != old_department_id:
            record = ChangeRecord(
                member_id=member.id,
                change_type='调岗',
                old_department_id=old_department_id,
                new_department_id=kwargs['department_id'],
                old_position_id=old_position_id,
                new_position_id=kwargs.get('position_id', old_position_id),
                reason=kwargs.get('reason', '部门调整')
            )
            db.session.add(record)
            db.session.commit()
        
        elif 'position_id' in kwargs and kwargs['position_id'] != old_position_id:
            record = ChangeRecord(
                member_id=member.id,
                change_type='调岗',
                old_department_id=old_department_id,
                new_department_id=old_department_id,
                old_position_id=old_position_id,
                new_position_id=kwargs['position_id'],
                reason=kwargs.get('reason', '职位调整')
            )
            db.session.add(record)
            db.session.commit()
    
    return member

def delete_member(member_id):
    member = Member.query.get(member_id)
    if member:
        record = ChangeRecord(
            member_id=member.id,
            change_type='离职',
            old_department_id=member.department_id,
            old_position_id=member.position_id,
            reason='成员离职'
        )
        db.session.add(record)
        
        member.status = 'inactive'
        db.session.commit()
        return True
    return False

def get_statistics():
    total_members = Member.query.filter_by(status='active').count()
    total_departments = Department.query.count()
    total_positions = Position.query.count()
    
    department_stats = []
    for dept in Department.query.all():
        count = Member.query.filter_by(department_id=dept.id, status='active').count()
        department_stats.append({
            'name': dept.name,
            'count': count
        })
    
    recent_records = ChangeRecord.query.order_by(ChangeRecord.created_at.desc()).limit(10).all()
    
    return {
        'total_members': total_members,
        'total_departments': total_departments,
        'total_positions': total_positions,
        'department_stats': department_stats,
        'recent_records': recent_records
    }
