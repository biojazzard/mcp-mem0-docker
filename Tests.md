# Testing Documentation

## Running Tests

From the project root directory, run:

```bash
pytest tests/ -v --cov
```

## Test Structure

Tests are located in the `tests/` directory and consist of:

- `test_mcp_server.py` (32 tests)
  - Memory Save Tests
    - test_memory_save (basic functionality)
    - test_memory_save_edge_cases (empty and very long content)
    - test_memory_save_special_characters (special character handling)
    - test_memory_save_unicode_characters (Unicode support)
    - test_memory_save_newlines_and_tabs (formatting)
    - test_memory_save_exception_detail (error handling)
    - test_memory_save_with_custom_user_id (user ID handling)

  - Memory Get All Tests
    - test_memory_get_all (basic functionality)
    - test_memory_get_all_empty_results
    - test_memory_get_all_different_result_format
    - test_memory_get_all_complex_content (nested structures)
    - test_memory_get_all_pagination
    - test_memory_get_all_unexpected_format
    - test_memory_get_all_exception_handling

  - Memory Search Tests
    - test_memory_search (basic functionality)
    - test_memory_search_empty_results
    - test_memory_search_different_result_format
    - test_memory_search_unexpected_format
    - test_memory_search_exception_handling

  - Memory Delete Tests
    - test_memory_delete_success
    - test_memory_delete_no_results
    - test_memory_delete_different_result_format
    - test_memory_delete_missing_id
    - test_memory_delete_with_memory_id
    - test_memory_delete_exception_handling
    - test_memory_delete_search_exception

  - General Error Handling
    - test_error_handling (comprehensive error scenarios)

- `test_utils.py` (2 tests)
  - test_get_mem0_client_openai
  - test_get_mem0_client_ollama

## Test Coverage

Current test coverage: 76% total

- `src/main.py`: 70% coverage
- `src/utils.py`: 94% coverage

## Test Features

- Comprehensive mock fixtures for Memory client testing
- Extensive error handling and edge case coverage
- Support for various data formats and structures
- Unicode and special character testing
- Pagination support testing
- Complex nested data structure handling
- Exception handling for various failure scenarios

## Notes

- Tests use pytest with asyncio support for asynchronous testing
- Mock objects extensively used for dependency injection
- Coverage reporting is configured in pyproject.toml and .coverage
- Test files follow the naming pattern "test_*.py"
- The mcp-mem0/tests/ directory is a duplicate and should not be used
- Tests include detailed assertions for both successful and error scenarios
- Each test function includes descriptive docstrings explaining its purpose
