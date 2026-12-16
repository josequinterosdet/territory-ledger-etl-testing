import great_expectations as gx


def test_fact_contract(db):
    context = gx.get_context(mode="ephemeral")
    source = context.data_sources.add_pandas(name="warehouse")
    asset = source.add_dataframe_asset(name="sales")
    definition = asset.add_batch_definition_whole_dataframe("snapshot")
    batch = definition.get_batch(batch_parameters={"dataframe": db.table("fact_sales").df()})
    for rule in [
        gx.expectations.ExpectColumnValuesToBeUnique(column="sale_id"),
        gx.expectations.ExpectColumnValuesToNotBeNull(column="account_key"),
        gx.expectations.ExpectColumnValuesToBeBetween(column="net", min_value=0),
        gx.expectations.ExpectColumnValuesToBeInSet(column="product_id", value_set=["P1","P2"]),
    ]:
        result = batch.validate(rule)
        assert result.success, result.result
