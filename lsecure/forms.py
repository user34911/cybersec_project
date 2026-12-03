from django import forms


class GambleForm(forms.Form):
    bet = forms.IntegerField(min_value=1)