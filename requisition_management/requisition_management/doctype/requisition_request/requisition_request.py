# Copyright (c) 2026, Anisa and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document
from frappe.utils import getdate, get_first_day, get_last_day, add_months, today, flt

class RequisitionRequest(Document):
	def validate(self):
		self.validate_amount()
		self.validate_date()
		self.validate_workflow()

	def validate_amount(self):
		"""
		Ensure that the amount is not negative.
		"""
		if flt(self.amount) <0:
			frappe.throw("Amount cannot be negative")

	def validate_date(self):
		"""
		Validate that the request date is within allowed range (present/current month).
		"""
		request_date = getdate(self.request_date)
		current_date = getdate(today())
		
		# Request date cannot be in the past
		if request_date < current_date:
			frappe.throw("The Request Date cannot be in the past. Please select a date within the current month.")

		# Request date cannot be in the next month
		current_month_start = get_first_day(current_date)
		current_month_end = get_last_day(current_date)
		
		# Allow dates only within the current month (or future dates not entering next month)
		next_month_start = get_first_day(add_months(current_date, 1))
		
		# Intentionally considering the request should be for current month
		if request_date >= next_month_start:
			frappe.throw("The Request Date cannot be in the next month or later. Please select a date within the current month.")

	def validate_workflow(self):
		# Budget Check on Approval
		if self.status== "Approved":
			self.check_finance_budget_approval()

		# Rejection Remarks Check
		if self.status == "Rejected":
			if not self.rejection_remarks:
				frappe.throw("Rejection Remarks are mandatory when rejecting a request.")

	def check_finance_budget_approval(self):
		"""
		Check if the department's monthly total exceeds the limit (50,000).
		"""
		from frappe.utils import get_first_day, get_last_day
		
		start_date = get_first_day(self.request_date)
		end_date = get_last_day(self.request_date)
		
		# Calculate total of already approved requests for this department in the current month
		existing_total = frappe.db.sql("""
			SELECT SUM(amount) FROM `tabRequisition Request`
			WHERE department = %s
			AND docstatus = 1
			AND status = 'Approved'
			AND request_date BETWEEN %s AND %s
			AND name != %s
		""", (self.department, start_date, end_date, self.name))
		
		current_total = flt(existing_total[0][0]) + flt(self.amount)
		
		# Check if total exceeds 50,000, considering this request
		if current_total > 50000:
			frappe.throw(f"Cannot approve. Monthly limit of 50,000 exceeded for {self.department}. Current Total: {current_total}")
