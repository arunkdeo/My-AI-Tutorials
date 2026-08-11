from mcp.server.fastmcp import FastMCP

math_mcp = FastMCP("MathMCPWizard")

@math_mcp.tool()
def add_numbers(first_number:float, second_number:float) -> float:
    """ __SUMMARY__
        Add two numbers first_number + second_number
    """
    return first_number + second_number

@math_mcp.tool()
def multiply_numbers(first_number:float, second_number:float) -> float:
    """ __SUMMARY__
        Multiply two numbers first_number * second_number
    """
    return first_number * second_number

@math_mcp.tool()
def find_mean(numbers) -> float:
    """__SUMMARY__
        find mean of given set of numbers        
    """
    return sum(numbers) / len(numbers)

if __name__== '__main__':
    math_mcp.run(transport='stdio')