import frappe

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data


def get_columns():
    return [
        {
            "label": "Branch",
            "fieldname": "branch",
            "fieldtype": "Link",
            "options": "Branch",
            "width": 180
        },
        {
            "label": "Month",
            "fieldname": "month",
            "fieldtype": "Data",
            "width": 120
        },
        {
            "label": "Total Requests",
            "fieldname": "total_requests",
            "fieldtype": "Int",
            "width": 120
        },
        {
            "label": "Total Amount",
            "fieldname": "total_amount",
            "fieldtype": "Currency",
            "width": 140
        },
        {
            "label": "Approved RR",
            "fieldname": "approved_rr",
            "fieldtype": "Int",
            "width": 120
        },
        {
            "label": "Rejected RR",
            "fieldname": "rejected_rr",
            "fieldtype": "Int",
            "width": 120
        },
    ]


def get_data(filters):
    conditions = []
    values = {}

    if filters.get("branch"):
        conditions.append("branch = %(branch)s")
        values["branch"] = filters.get("branch")

    if filters.get("from_date"):
        conditions.append("request_date >= %(from_date)s")
        values["from_date"] = filters.get("from_date")

    if filters.get("to_date"):
        conditions.append("request_date <= %(to_date)s")
        values["to_date"] = filters.get("to_date")

    where_clause = " AND ".join(conditions)
    if where_clause:
        where_clause = "WHERE " + where_clause

    query = f"""
        SELECT
            branch,
            DATE_FORMAT(request_date, '%%Y-%%m') AS month,
            COUNT(name) AS total_requests,
            SUM(amount) AS total_amount,
            SUM(CASE WHEN status = 'Approved' THEN 1 ELSE 0 END) AS approved_rr,
            SUM(CASE WHEN status = 'Rejected' THEN 1 ELSE 0 END) AS rejected_rr
        FROM `tabRequisition Request`
        {where_clause}
        GROUP BY branch, month
        ORDER BY month DESC
        LIMIT 1000
    """

    return frappe.db.sql(query, values, as_dict=True)
