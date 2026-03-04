from unittest.mock import MagicMock, patch, ANY
import pytest
from mcp_manager import MCPManager # Import the class to be tested

@pytest.fixture
def mcp_manager_with_mocked_dependencies():
    """Fixture to provide an MCPManager instance with mocked audit_logger functions."""
    with (patch('mcp_manager.log_audit') as mock_log_audit, 
         patch('mcp_manager._create_recovery_task') as mock_create_recovery_task):
        manager = MCPManager()
        # We will mock the clients dictionary on a per-test basis
        manager.clients = {} 
        yield manager, mock_log_audit, mock_create_recovery_task

def test_execute_action_unknown_mcp(mcp_manager_with_mocked_dependencies):
    """
    Test that execute_action correctly handles an unknown MCP name.
    It should return a failure response and log an audit event.
    """
    manager, mock_log_audit, mock_create_recovery_task = mcp_manager_with_mocked_dependencies

    # Call execute_action with an MCP name that is not in manager.clients
    unknown_mcp_name = "unknown_mcp"
    action = "some_action"
    payload = {"data": "test"}
    domain = "Business"

    response = manager.execute_action(unknown_mcp_name, action, payload, domain)

    # Assert that the response indicates failure
    assert response["success"] is False
    assert "Unknown MCP" in response["error"]
    assert unknown_mcp_name in response["error"]

    # Assert that log_audit was called for the error
    mock_log_audit.assert_called_once_with(
        "MCP_MANAGER_ERROR",
        {
            "mcp_name": unknown_mcp_name,
            "action": action,
            "error": f"Unknown MCP: {unknown_mcp_name}",
            "duration": ANY
        },
        domain=domain
    )
    # Ensure _create_recovery_task was NOT called for this type of error
    mock_create_recovery_task.assert_not_called()

def test_execute_action_mcp_returns_logical_failure(mcp_manager_with_mocked_dependencies):
    """
    Test that execute_action correctly handles an MCP client returning success: False.
    It should return the client's error response and log a logical error.
    """
    manager, mock_log_audit, mock_create_recovery_task = mcp_manager_with_mocked_dependencies

    # Configure a mock client to return a logical failure
    mock_client_instance = MagicMock()
    mock_client_instance.execute.return_value = {"success": False, "error": "Invalid input provided"}
    
    mcp_name = "email"
    # Place the mock client into the manager's clients dictionary
    manager.clients[mcp_name] = mock_client_instance

    action = "send_email"
    payload = {"to": "invalid@example.com"}
    domain = "Business"

    response = manager.execute_action(mcp_name, action, payload, domain)

    # Assert that the response indicates failure and contains the client's error
    assert response["success"] is False
    assert "Invalid input provided" in response["error"]

    # Assert that log_audit was called for logical error
    assert mock_log_audit.call_count == 2 # One for initiated, one for logical error
    call_args_list = mock_log_audit.call_args_list
    
    # Check the second call, which should be the logical error
    logical_error_call_args = call_args_list[1].args
    logical_error_call_kwargs = call_args_list[1].kwargs
    assert logical_error_call_args[0] == "MCP_LOGICAL_ERROR"
    assert logical_error_call_args[1]['mcp_name'] == mcp_name
    assert logical_error_call_args[1]['action'] == action
    assert "Invalid input provided" in logical_error_call_args[1]['error']

    # Ensure _create_recovery_task was NOT called for logical errors
    mock_create_recovery_task.assert_not_called()

def test_execute_action_mcp_raises_exception(mcp_manager_with_mocked_dependencies):
    """
    Test that execute_action handles exceptions raised by MCP clients,
    logs transient failures, retries, and creates a recovery task on critical failure.
    """
    manager, mock_log_audit, mock_create_recovery_task = mcp_manager_with_mocked_dependencies

    # Configure a mock client to always raise an exception
    mock_client_instance = MagicMock()
    mock_client_instance.execute.side_effect = Exception("Connection refused")
    
    mcp_name = "odoo"
    # Place the mock client into the manager's clients dictionary
    manager.clients[mcp_name] = mock_client_instance

    action = "fetch_data"
    payload = {}
    domain = "Business"

    # Temporarily set MAX_RETRIES to a lower number for faster test execution
    original_max_retries = manager.MAX_RETRIES
    manager.MAX_RETRIES = 2 # Test with 2 retries (1 initial + 1 retry = 2 attempts)

    response = manager.execute_action(mcp_name, action, payload, domain)

    # Restore original MAX_RETRIES
    manager.MAX_RETRIES = original_max_retries

    # Assert that the response indicates critical failure
    assert response["success"] is False
    assert "Failed to execute action" in response["error"]
    assert "Recovery task created" in response["error"]

    # Assert that the client's execute method was called MAX_RETRIES times
    # (1 initial call + MAX_RETRIES - 1 retries)
    assert mock_client_instance.execute.call_count == 2 # With MAX_RETRIES=2, it's 2 calls

    # Assert that log_audit was called for initiated, then for each transient failure, and finally critical failure
    # 1 (initiated) + 2 (transient failures) + 1 (critical failure) = 4 calls
    assert mock_log_audit.call_count == 4
    
    # Check that _create_recovery_task was called once for the critical failure
    mock_create_recovery_task.assert_called_once()
    assert mock_create_recovery_task.call_args.args[0] == mcp_name
    assert mock_create_recovery_task.call_args.args[1] == action
    assert "Connection refused" in mock_create_recovery_task.call_args.args[3]
    assert mock_create_recovery_task.call_args.kwargs['domain'] == domain