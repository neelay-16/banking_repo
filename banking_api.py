# Banking Conversational AI Agent - API Structure
# This example uses FastAPI for the backend

from fastapi import FastAPI, HTTPException, Depends, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from datetime import datetime, date
from decimal import Decimal
import json

app = FastAPI(title="Banking AI Agent API", version="1.0.0")
security = HTTPBearer()

# Pydantic Models for Request/Response
class CustomerAuth(BaseModel):
    customer_id: str
    phone_number: str
    pin: Optional[str] = None

class AccountInfo(BaseModel):
    account_number: str
    account_type: str
    balance: float
    currency: str
    status: str
    opened_date: date

class Transaction(BaseModel):
    transaction_id: str
    date: datetime
    amount: float
    description: str
    type: str  # debit/credit
    balance_after: float
    merchant: Optional[str] = None

class LoanInfo(BaseModel):
    loan_id: str
    loan_type: str
    principal_amount: float
    outstanding_balance: float
    monthly_payment: float
    next_due_date: date
    interest_rate: float

class CreditCardInfo(BaseModel):
    card_number_masked: str
    card_type: str
    credit_limit: float
    available_credit: float
    current_balance: float
    minimum_payment: float
    due_date: date

# Sample Banking Data
SAMPLE_CUSTOMERS = {
    "CUST001": {
        "customer_id": "CUST001",
        "name": "John Smith",
        "phone": "+1234567890",
        "email": "john.smith@email.com",
        "accounts": [
            {
                "account_number": "ACC123456789",
                "account_type": "Savings",
                "balance": 15750.50,
                "currency": "USD",
                "status": "Active",
                "opened_date": "2020-03-15"
            },
            {
                "account_number": "ACC987654321",
                "account_type": "Checking",
                "balance": 3250.75,
                "currency": "USD",
                "status": "Active",
                "opened_date": "2020-03-15"
            }
        ],
        "transactions": [
            {
                "transaction_id": "TXN001",
                "account_number": "ACC123456789",
                "date": "2025-09-01T10:30:00",
                "amount": -50.00,
                "description": "ATM Withdrawal",
                "type": "debit",
                "balance_after": 15750.50,
                "merchant": "Chase ATM #1234"
            },
            {
                "transaction_id": "TXN002",
                "account_number": "ACC123456789",
                "date": "2025-08-30T14:22:00",
                "amount": 2500.00,
                "description": "Salary Deposit",
                "type": "credit",
                "balance_after": 15800.50,
                "merchant": "ABC Corp Payroll"
            },
            {
                "transaction_id": "TXN003",
                "account_number": "ACC987654321",
                "date": "2025-08-29T09:15:00",
                "amount": -125.99,
                "description": "Grocery Shopping",
                "type": "debit",
                "balance_after": 3250.75,
                "merchant": "Fresh Market Store"
            }
        ],
        "loans": [
            {
                "loan_id": "LOAN001",
                "loan_type": "Home Mortgage",
                "principal_amount": 250000.00,
                "outstanding_balance": 187500.00,
                "monthly_payment": 1850.00,
                "next_due_date": "2025-09-15",
                "interest_rate": 3.5
            }
        ],
        "credit_cards": [
            {
                "card_number_masked": "**** **** **** 1234",
                "card_type": "Visa Platinum",
                "credit_limit": 10000.00,
                "available_credit": 7500.00,
                "current_balance": 2500.00,
                "minimum_payment": 75.00,
                "due_date": "2025-09-20"
            }
        ]
    },
    "CUST002": {
        "customer_id": "CUST002",
        "name": "Sarah Johnson",
        "phone": "+1987654321",
        "email": "sarah.johnson@email.com",
        "accounts": [
            {
                "account_number": "ACC555666777",
                "account_type": "Checking",
                "balance": 8900.25,
                "currency": "USD",
                "status": "Active",
                "opened_date": "2019-07-10"
            }
        ],
        "transactions": [
            {
                "transaction_id": "TXN004",
                "account_number": "ACC555666777",
                "date": "2025-09-02T08:45:00",
                "amount": -75.50,
                "description": "Utility Bill Payment",
                "type": "debit",
                "balance_after": 8900.25,
                "merchant": "City Electric Company"
            }
        ],
        "loans": [],
        "credit_cards": []
    }
}

# Banking Knowledge Base
BANKING_KNOWLEDGE = {
    "account_types": {
        "savings": "Savings accounts earn interest and are ideal for long-term savings goals.",
        "checking": "Checking accounts are designed for daily transactions and bill payments.",
        "business": "Business accounts offer features tailored for business operations."
    },
    "fees": {
        "atm_withdrawal": "$2.50 for out-of-network ATMs",
        "overdraft": "$35.00 per overdraft transaction",
        "wire_transfer": "$25.00 domestic, $45.00 international"
    },
    "interest_rates": {
        "savings": "Current rate: 2.5% APY",
        "checking": "Current rate: 0.1% APY",
        "cd_12_month": "Current rate: 4.2% APY"
    },
    "hours": {
        "branches": "Monday-Friday: 9:00 AM - 5:00 PM, Saturday: 9:00 AM - 2:00 PM",
        "customer_service": "24/7 phone support available"
    }
}

# Authentication function
async def verify_customer(credentials: HTTPAuthorizationCredentials = Security(security)):
    # In production, verify JWT token or API key
    token = credentials.credentials
    if token != "valid_agent_token":
        raise HTTPException(status_code=401, detail="Invalid authentication")
    return token

# API Endpoints for ElevenLabs Agent

@app.post("/authenticate_customer")
async def authenticate_customer(auth_data: CustomerAuth, token: str = Depends(verify_customer)):
    """Authenticate customer using phone number and optional PIN"""
    for customer_id, customer in SAMPLE_CUSTOMERS.items():
        if customer["phone"] == auth_data.phone_number:
            return {
                "success": True,
                "customer_id": customer_id,
                "name": customer["name"],
                "message": f"Welcome back, {customer['name']}!"
            }
    
    raise HTTPException(status_code=404, detail="Customer not found")

@app.get("/customer/{customer_id}/accounts")
async def get_customer_accounts(customer_id: str, token: str = Depends(verify_customer)):
    """Get all accounts for a customer"""
    if customer_id not in SAMPLE_CUSTOMERS:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    accounts = SAMPLE_CUSTOMERS[customer_id]["accounts"]
    return {"accounts": accounts}

@app.get("/customer/{customer_id}/account/{account_number}/balance")
async def get_account_balance(customer_id: str, account_number: str, token: str = Depends(verify_customer)):
    """Get specific account balance"""
    customer = SAMPLE_CUSTOMERS.get(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    for account in customer["accounts"]:
        if account["account_number"] == account_number:
            return {
                "account_number": account_number,
                "balance": account["balance"],
                "currency": account["currency"],
                "account_type": account["account_type"]
            }
    
    raise HTTPException(status_code=404, detail="Account not found")

@app.get("/customer/{customer_id}/transactions")
async def get_recent_transactions(
    customer_id: str, 
    account_number: Optional[str] = None,
    limit: int = 10,
    token: str = Depends(verify_customer)
):
    """Get recent transactions for customer"""
    customer = SAMPLE_CUSTOMERS.get(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    transactions = customer["transactions"]
    
    if account_number:
        transactions = [t for t in transactions if t["account_number"] == account_number]
    
    # Sort by date (most recent first) and limit
    sorted_transactions = sorted(transactions, key=lambda x: x["date"], reverse=True)[:limit]
    
    return {"transactions": sorted_transactions}

@app.get("/customer/{customer_id}/loans")
async def get_customer_loans(customer_id: str, token: str = Depends(verify_customer)):
    """Get all loans for a customer"""
    customer = SAMPLE_CUSTOMERS.get(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return {"loans": customer["loans"]}

@app.get("/customer/{customer_id}/credit_cards")
async def get_customer_credit_cards(customer_id: str, token: str = Depends(verify_customer)):
    """Get all credit cards for a customer"""
    customer = SAMPLE_CUSTOMERS.get(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    return {"credit_cards": customer["credit_cards"]}

@app.get("/knowledge/account_types")
async def get_account_types_info(token: str = Depends(verify_customer)):
    """Get information about different account types"""
    return BANKING_KNOWLEDGE["account_types"]

@app.get("/knowledge/fees")
async def get_fee_information(token: str = Depends(verify_customer)):
    """Get current fee structure"""
    return BANKING_KNOWLEDGE["fees"]

@app.get("/knowledge/rates")
async def get_interest_rates(token: str = Depends(verify_customer)):
    """Get current interest rates"""
    return BANKING_KNOWLEDGE["interest_rates"]

@app.get("/knowledge/hours")
async def get_banking_hours(token: str = Depends(verify_customer)):
    """Get branch and service hours"""
    return BANKING_KNOWLEDGE["hours"]

@app.post("/transfer")
async def initiate_transfer(
    customer_id: str,
    from_account: str,
    to_account: str,
    amount: float,
    token: str = Depends(verify_customer)
):
    """Initiate a transfer between accounts (simulation)"""
    # In production, this would connect to your banking system
    return {
        "success": True,
        "transfer_id": "TRF001",
        "message": f"Transfer of ${amount} from {from_account} to {to_account} initiated successfully",
        "estimated_completion": "2025-09-02T16:00:00"
    }

@app.get("/customer/{customer_id}/summary")
async def get_customer_summary(customer_id: str, token: str = Depends(verify_customer)):
    """Get complete customer financial summary"""
    customer = SAMPLE_CUSTOMERS.get(customer_id)
    if not customer:
        raise HTTPException(status_code=404, detail="Customer not found")
    
    total_deposits = sum(acc["balance"] for acc in customer["accounts"])
    total_loans = sum(loan["outstanding_balance"] for loan in customer["loans"])
    total_credit_debt = sum(card["current_balance"] for card in customer["credit_cards"])
    
    return {
        "customer_name": customer["name"],
        "total_deposits": total_deposits,
        "total_loans": total_loans,
        "total_credit_debt": total_credit_debt,
        "net_worth": total_deposits - total_loans - total_credit_debt,
        "account_count": len(customer["accounts"]),
        "loan_count": len(customer["loans"]),
        "credit_card_count": len(customer["credit_cards"])
    }

# Additional sample customers and data
ADDITIONAL_SAMPLE_DATA = {
    "CUST003": {
        "customer_id": "CUST003",
        "name": "Michael Chen",
        "phone": "+1555123456",
        "email": "michael.chen@email.com",
        "accounts": [
            {
                "account_number": "ACC111222333",
                "account_type": "Business Checking",
                "balance": 45300.00,
                "currency": "USD",
                "status": "Active",
                "opened_date": "2021-01-20"
            },
            {
                "account_number": "ACC444555666",
                "account_type": "Business Savings",
                "balance": 125000.00,
                "currency": "USD",
                "status": "Active",
                "opened_date": "2021-01-20"
            }
        ],
        "transactions": [
            {
                "transaction_id": "TXN005",
                "account_number": "ACC111222333",
                "date": "2025-09-02T11:30:00",
                "amount": 5000.00,
                "description": "Client Payment Received",
                "type": "credit",
                "balance_after": 45300.00,
                "merchant": "TechCorp Solutions"
            },
            {
                "transaction_id": "TXN006",
                "account_number": "ACC111222333",
                "date": "2025-09-01T16:45:00",
                "amount": -1250.00,
                "description": "Office Supplies",
                "type": "debit",
                "balance_after": 40300.00,
                "merchant": "Business Depot"
            }
        ],
        "loans": [
            {
                "loan_id": "LOAN002",
                "loan_type": "Business Line of Credit",
                "principal_amount": 50000.00,
                "outstanding_balance": 12000.00,
                "monthly_payment": 800.00,
                "next_due_date": "2025-09-10",
                "interest_rate": 5.25
            }
        ],
        "credit_cards": []
    }
}

# Extend the sample data
SAMPLE_CUSTOMERS.update(ADDITIONAL_SAMPLE_DATA)

# Function definitions for ElevenLabs Agent
AGENT_FUNCTIONS = [
    {
        "name": "authenticate_customer",
        "description": "Authenticate a customer using their phone number",
        "parameters": {
            "type": "object",
            "properties": {
                "phone_number": {
                    "type": "string",
                    "description": "Customer's phone number"
                }
            },
            "required": ["phone_number"]
        }
    },
    {
        "name": "get_account_balance",
        "description": "Get the current balance for a specific account",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string",
                    "description": "Customer ID"
                },
                "account_number": {
                    "type": "string",
                    "description": "Account number (optional, if not provided, shows all accounts)"
                }
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "get_recent_transactions",
        "description": "Get recent transactions for customer accounts",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string",
                    "description": "Customer ID"
                },
                "account_number": {
                    "type": "string",
                    "description": "Specific account number (optional)"
                },
                "limit": {
                    "type": "integer",
                    "description": "Number of transactions to return (default: 5)"
                }
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "get_loan_information",
        "description": "Get loan details and payment information",
        "parameters": {
            "type": "object",
            "properties": {
                "customer_id": {
                    "type": "string",
                    "description": "Customer ID"
                }
            },
            "required": ["customer_id"]
        }
    },
    {
        "name": "get_banking_hours",
        "description": "Get branch hours and customer service availability",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    },
    {
        "name": "get_fee_information",
        "description": "Get current fee structure for various banking services",
        "parameters": {
            "type": "object",
            "properties": {},
            "required": []
        }
    }
]

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="192.168.29.87", port=8000)