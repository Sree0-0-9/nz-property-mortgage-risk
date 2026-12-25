let
    Raw = File.Contents(SourcePath),
    Rows = Csv.Document(Raw, [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),
    Headers = Table.PromoteHeaders(Rows, [PromoteAllScalars=true]),
    Typed = Table.TransformColumnTypes(Headers, {{"market", type text}, {"scenario", type text}, {"loans", type number}, {"exposure", type number}, {"payments", type number}, {"gross_income", type number}, {"stretched", type number}, {"underwater", type number}, {"shortfall", type number}, {"both", type number}, {"security_value", type number}, {"exposed_balance", type number}}, "en-NZ")
in
    Typed