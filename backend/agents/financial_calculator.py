
import math
import json


def validate_inputs(amount, annual_rate, years):

    values = [amount, annual_rate, years]

    if not all(math.isfinite(v) for v in values):
        raise ValueError("Inputs must be finite numbers.")

    if amount <= 0:
        raise ValueError("Amount must be positive.")

    if annual_rate < 0:
        raise ValueError("Interest rate cannot be negative.")

    if years <= 0:
        raise ValueError("Duration must be positive.")


# EMI CALCULATOR

def calculate_emi(principal, annual_rate, years):

    validate_inputs(principal, annual_rate, years)

    months = round(years * 12)

    if months < 1:
        raise ValueError("Minimum duration is one month.")

    monthly_rate = annual_rate / 1200

    if monthly_rate == 0:
        emi = principal / months

    else:
        emi = (
            principal * monthly_rate
            / -math.expm1(
                -months * math.log1p(monthly_rate)
            )
        )

    total_payment = emi * months
    total_interest = total_payment - principal

    return {
        "calculator": "EMI",
        "loan_amount": round(principal, 2),
        "monthly_emi": round(emi, 2),
        "total_interest": round(total_interest, 2),
        "total_payment": round(total_payment, 2),
        "duration_months": months,
        "currency": "INR"
    }


# SIP CALCULATOR

def calculate_sip(monthly_investment, annual_rate, years):

    validate_inputs(
        monthly_investment, annual_rate, years
    )

    months = round(years * 12)

    if months < 1:
        raise ValueError("Minimum duration is one month.")

    monthly_rate = annual_rate / 1200

    invested_amount = monthly_investment * months

    if monthly_rate == 0:
        future_value = invested_amount

    else:
        future_value = (
            monthly_investment
            * math.expm1(
                months * math.log1p(monthly_rate)
            )
            / monthly_rate
            * (1 + monthly_rate)
        )

    estimated_returns = future_value - invested_amount

    return {
        "calculator": "SIP",
        "monthly_investment": round(monthly_investment, 2),
        "invested_amount": round(invested_amount, 2),
        "estimated_returns": round(estimated_returns, 2),
        "estimated_value": round(future_value, 2),
        "currency": "INR",
        "notice": "Estimated returns are not guaranteed."
    }


# SIMPLE INTEREST CALCULATOR

def calculate_simple_interest(principal, annual_rate, years):

    validate_inputs(principal, annual_rate, years)

    interest = principal * annual_rate * years / 100

    return {
        "calculator": "Simple Interest",
        "principal": round(principal, 2),
        "interest": round(interest, 2),
        "total_amount": round(principal + interest, 2),
        "currency": "INR"
    }


# COMPOUND INTEREST CALCULATOR

def calculate_compound_interest(
    principal,
    annual_rate,
    years,
    frequency=1
):

    validate_inputs(principal, annual_rate, years)

    if frequency not in [1, 2, 4, 12, 365]:
        raise ValueError("Invalid compounding frequency.")

    amount = principal * (
        1 + annual_rate / (100 * frequency)
    ) ** (frequency * years)

    return {
        "calculator": "Compound Interest",
        "principal": round(principal, 2),
        "interest": round(amount - principal, 2),
        "total_amount": round(amount, 2),
        "compounding_frequency": frequency,
        "currency": "INR"
    }


# TEST ALL CALCULATORS

if __name__ == "__main__":

    print("\nFINORA AI - FINANCIAL CALCULATOR TEST")

    results = [
        calculate_emi(500000, 9, 5),

        calculate_sip(5000, 12, 10),

        calculate_simple_interest(100000, 8, 5),

        calculate_compound_interest(100000, 8, 5)
    ]

    for result in results:

        print(
            json.dumps(
                result,
                indent=4,
                ensure_ascii=False
            )
        )

        print("-" * 60)
