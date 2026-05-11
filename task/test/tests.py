from hstest import dynamic_test, StageTest, CheckResult, TestedProgram
import re

class StockAnalyzerTest(StageTest):

    @dynamic_test(time_limit=0)
    def run_and_test_program(self):
        program = TestedProgram()
        output = program.start()

        if not output:
            return CheckResult.wrong("The program did not produce any output.")

        # Check for McpListTools
        mcp_list_match = re.search(r"McpListTools\((.*?)\)", output, re.DOTALL)
        if not mcp_list_match:
            return CheckResult.wrong("Looks like your MCP configuration is incorrect. "
                                     "The model should call McpListTools first.")
        mcp_list_content = mcp_list_match.group(1)

        if not re.search(r"server_label='AlphaVantage'", mcp_list_content, re.IGNORECASE):
            return CheckResult.wrong("Your MCP server's label should be 'AlphaVantage'.")
        if "TOOL_LIST" not in mcp_list_content:
            return CheckResult.wrong("McpListTools should contain 'TOOL_LIST'.")

        # Check for McpCall entries (there should be multiple calls now)
        mcp_call_matches = re.findall(r"McpCall\((.*?)\)", output, re.DOTALL)
        if not mcp_call_matches:
            return CheckResult.wrong("The output does not contain 'McpCall'.")

        # Basic validation on at least one McpCall
        any_mcp_call = "".join(mcp_call_matches)
        if "type='mcp_call'" not in any_mcp_call:
            return CheckResult.wrong("McpCall should have type 'mcp_call'.")
        if "name='TOOL_CALL'" not in any_mcp_call:
            return CheckResult.wrong("McpCall should have name 'TOOL_CALL'.")
        if not re.search(r"server_label='AlphaVantage'", any_mcp_call, re.IGNORECASE):
            return CheckResult.wrong("Your MCP server's label should be 'AlphaVantage'.")

        # Helper to check if there exists a McpCall containing all required substrings
        def has_call_with(substrings):
            for call in mcp_call_matches:
                if all(sub in call for sub in substrings):
                    return True
            return False

        # 1) Monthly time series for AAPL
        if not has_call_with(['TIME_SERIES_MONTHLY', 'symbol', 'AAPL']):
            return CheckResult.wrong("Expected a McpCall for 'TIME_SERIES_MONTHLY' with symbol 'AAPL'.")

        # Check for Code Interpreter
        ci_call_match = re.search(r"ResponseCodeInterpreterToolCall\(.*?container_id='(cntr_[a-zA-Z0-9]+)'.*?\)", output, re.DOTALL)
        if not ci_call_match:
            return CheckResult.wrong("The model did not use the code interpreter to analyze the data. "
                                     "Ensure your prompt asks for data analysis or calculations that require Python.")
        ci_content = ci_call_match.group(0)

        if 'container_id' not in ci_content:
            return CheckResult.wrong("The code interpreter call is missing a valid `container_id`.")
        if "type='code_interpreter_call'" not in ci_content:
            return CheckResult.wrong("The code interpreter tool call was not found. Ensure that your prompt asks for data analysis or calculations that require Python.")
        if "status='completed'" not in ci_content:
            return CheckResult.wrong("The code interpreter tool call status should be 'completed'.")


        # Check for AnnotationContainerFileCitation
        if "AnnotationContainerFileCitation" not in output:
            return CheckResult.wrong("The response does not contain an `AnnotationContainerFileCitation`. "
                                     "Ensure that the model generates a file to visualize the data.")

        citation_match = re.search(r"AnnotationContainerFileCitation\((.*?)\)", output, re.DOTALL)
        if not citation_match:
            return CheckResult.wrong("Failed to parse `AnnotationContainerFileCitation` from the output.")

        citation_content = citation_match.group(1)

        if "file_id='cfile_" not in citation_content:
            return CheckResult.wrong("The citation is missing a valid `file_id`. It should start with 'cfile_'.")

        if not re.search(r"filename='.*?\.png'", citation_content):
            return CheckResult.wrong("The citation filename must end with '.png'.")

        if "type='container_file_citation'" not in citation_content:
            return CheckResult.wrong("The citation type must be 'container_file_citation'.")

        if "ResponseOutputMessage" not in output:
            return CheckResult.wrong("The output does not contain 'ResponseOutputMessage'."
                                     "Did you print `response.output`?")
        if not re.search(r"id='msg_[a-zA-Z0-9]+'", output):
            return CheckResult.wrong("The output message ID is incorrect. This is likely due to a formatting issue in the model output.")
        if not re.search(r"role='assistant'", output):
            return CheckResult.wrong("The output should be from the assistant role. This is likely due to a formatting issue in the model output.")
        if not re.search(r"status='completed'", output):
            return CheckResult.wrong("The output message status should be 'completed'.")
        if not re.search(r"type='message'", output):
            return CheckResult.wrong("The output message type should be 'message'.")
        if not re.search(r"type='output_text'", output):
            return CheckResult.wrong("The output message should contain content with type 'output_text'.")

        return CheckResult.correct()


if __name__ == '__main__':
    StockAnalyzerTest().run_tests()
