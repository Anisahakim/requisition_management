import frappe

def requisition_request_has_permission(doc, user=None):
    if not user:
        user = frappe.session.user

    if user == "Administrator" or "System Manager" in frappe.get_roles(user):
        return True
    

    if doc.owner == user:
        return True
        

    roles = frappe.get_roles(user)
    if "Branch Manager" in roles and doc.status == "Pending Branch Manager Approval":
        return True
    if "Finance Manager" in roles and (doc.status == "Pending Finance Manager Approval" or doc.status == "Approved" or doc.status == "Rejected"):
        return True
        
    return False

def requisition_request_query_conditions(user):
    if not user:
        user = frappe.session.user

    if user == "Administrator" or "System Manager" in frappe.get_roles(user):
        return ""
    
    conditions = [f"`tabRequisition Request`.owner = '{user}'"]
    
    roles = frappe.get_roles(user)
    if "Branch Manager" in roles:
        conditions.append("`tabRequisition Request`.status = 'Pending Branch Manager Approval'")
    if "Finance Manager" in roles:
        conditions.append("(`tabRequisition Request`.status = 'Pending Finance Manager Approval' OR `tabRequisition Request`.status = 'Approved' OR `tabRequisition Request`.status = 'Rejected')")
        
    return "(" + " OR ".join(conditions) + ")"
