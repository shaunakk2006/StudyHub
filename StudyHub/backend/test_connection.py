from database import check_connection

#test if the database connection works
def test_database_connection():
    #the query should return the number one
    assert check_connection() == 1