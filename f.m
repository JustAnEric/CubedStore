DECLARE $api_key as '...secret...'

BEGIN /products
GET_HEADER 'Authorization' $auth
IF NOT $auth {
    return SERVE 401 {
        status: "error"
        exitcode: 401
        message: "Unauthorized"
    }
}
IF $auth NOT EQUAL TO $api_key {
    return SERVE 401 {
        status: "error"
        exitcode: 401
        message: "Unauthorized"
    }
}
return SERVE 200 {
    status: "success"
    exitcode: 200
    products: <List of object Product>
}