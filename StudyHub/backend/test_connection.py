from database import check_connection
#Test to check if the database connection is successful
def test_database_connection():
    assert check_connection() == 1