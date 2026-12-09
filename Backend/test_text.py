from analyzer import analyze

text = """
Company: Microsoft

Role: Software Engineer

We are hiring Python developers.

Website: https://careers.microsoft.com

Email: careers@microsoft.com
"""

result = analyze(text)

print(result)