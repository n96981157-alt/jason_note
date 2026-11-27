from gplearn.genetic import SymbolicTransformer
from common import make_xy
X_train, y_train, X_valid, y_valid = make_xy()
st = SymbolicTransformer(generations=5, population_size=300, hall_of_fame=50, n_components=5,
    function_set=["add", "sub", "mul", "div", "sqrt", "log", "abs", "neg"],
    metric="spearman", parsimony_coefficient=0.0005, random_state=0)
st.fit(X_train, y_train)
for prog in st._best_programs[:3]:
    print(prog)
