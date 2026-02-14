def fill_explanation():
    from .data import DATABASE
    from . import concept
    DATABASE.df.fillna('', inplace=True)
    for idx, row in DATABASE.df.iterrows():
        if not row["explanation"]:
            explanation = concept.gen_explanation(row["name"])
            DATABASE.df.at[idx, "explanation"] = explanation # type: ignore
            print(f"Filled explanation for concept: {row['name']}")
        else:
            print(f"Explanation already exists for concept: {row['name']}")
    DATABASE.save()