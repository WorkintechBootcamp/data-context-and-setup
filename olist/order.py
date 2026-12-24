import pandas as pd
import numpy as np
from olist.utils import haversine_distance
from olist.data import Olist


class Order:

    def __init__(self):
        self.data = Olist().get_data()

    def get_wait_time(self, is_delivered=True):
        orders = self.data['orders'].copy()
        delivered = orders["order_status"] == "delivered"
        teslim_edilenler = orders[delivered].copy()
        teslim_edilenler["order_purchase_timestamp"] = pd.to_datetime(teslim_edilenler["order_purchase_timestamp"])
        teslim_edilenler["order_delivered_carrier_date"] = pd.to_datetime(teslim_edilenler["order_delivered_carrier_date"])
        teslim_edilenler["order_delivered_customer_date"] = pd.to_datetime(teslim_edilenler["order_delivered_customer_date"])
        teslim_edilenler["order_estimated_delivery_date"] = pd.to_datetime(teslim_edilenler["order_estimated_delivery_date"])

        teslim_edilenler.dtypes

        wait_fark  = teslim_edilenler["order_delivered_customer_date"] - teslim_edilenler["order_purchase_timestamp"]
        wait_time = wait_fark / pd.Timedelta(days=1)
        teslim_edilenler["wait_time"] = wait_time
        wait_time.head()

        expected_fark = teslim_edilenler["order_estimated_delivery_date"] - teslim_edilenler["order_purchase_timestamp"]
        expected_wait_time = expected_fark / pd.Timedelta(days=1)
        teslim_edilenler["expected_wait_time"] = expected_wait_time

        teslim_edilenler["delay_vs_expected"] = np.where(
            teslim_edilenler["wait_time"] > teslim_edilenler["expected_wait_time"],
            teslim_edilenler["wait_time"] - teslim_edilenler["expected_wait_time"],
            0
        )
        return teslim_edilenler[["order_id", "wait_time", "expected_wait_time", "delay_vs_expected", "order_status"]]

    def get_review_score(self):
        reviews = self.data['order_reviews'].copy()

        reviews["dim_is_five_star"] = np.where(reviews["review_score"] == 5, 1, 0)
        reviews["dim_is_one_star"] = np.where(reviews["review_score"] == 1, 1, 0)

        yeni_df_1 = reviews[["order_id","dim_is_five_star","dim_is_one_star","review_score"]]
        return  yeni_df_1

    def get_number_items(self):
        items = self.data['order_items'].copy()
        get_number_items = items.groupby("order_id")["order_item_id"].count().reset_index(name="number_of_items")
        return get_number_items

    def get_number_sellers(self):
        items = self.data['order_items'].copy()
        get_number_sellers = items.groupby("order_id")["seller_id"].nunique().reset_index(name="number_of_sellers")
        return get_number_sellers

    def get_price_and_freight(self):
        items = self.data['order_items'].copy()
        get_price_and_freight = items.groupby("order_id").agg({"price" : "sum" , "freight_value" : "sum"}).reset_index()
        return get_price_and_freight


    # Optional
    def get_distance_seller_customer(self):
        """
        Returns a DataFrame with:
        order_id, distance_seller_customer
        """
        pass  # YOUR CODE HERE

    def get_training_data(self,
                          is_delivered=True,
                          with_distance_seller_customer=False):
        wait_time = self.get_wait_time()
        review_score = self.get_review_score()
        number_items = self.get_number_items()
        number_sellers =self.get_number_sellers()
        price_and_freight=self.get_price_and_freight()

        get_training_data = wait_time
        for birlestirme in (review_score,number_items,number_sellers,price_and_freight):
            get_training_data = get_training_data.merge(birlestirme, on="order_id")
            # print(get_training_data.isna().sum()) // NA değerler kontrol edildi.
        get_training_data = get_training_data.dropna()
        return get_training_data
