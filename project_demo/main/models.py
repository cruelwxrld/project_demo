# This is an auto-generated Django model module.
# You'll have to do the following manually to clean this up:
#   * Rearrange models' order
#   * Make sure each model has one field with primary_key=True
#   * Make sure each ForeignKey and OneToOneField has `on_delete` set to the desired behavior
#   * Remove `managed = True` lines if you wish to allow Django to create, modify, and delete the table
# Feel free to rename the models, but don't rename db_table values or field names.
from django.db import models


class Manufacturer(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'manufacturer'


class Order(models.Model):
    id = models.AutoField(primary_key=True)
    date_order = models.DateField(blank=True, null=True)
    delivery_date = models.DateField(blank=True, null=True)
    pickup_points = models.ForeignKey('PickupPoints', on_delete=models.CASCADE, blank=True, null=True)
    user = models.ForeignKey('Users', on_delete=models.CASCADE, blank=True, null=True)
    delivery_code = models.IntegerField(blank=True, null=True)
    status = models.ForeignKey('OrderStatus', on_delete=models.CASCADE, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'order'


class OrderStatus(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'order_status'


class PickupPoints(models.Model):
    id = models.AutoField(primary_key=True)
    index = models.IntegerField(blank=True, null=True)
    city = models.CharField(max_length=255, blank=True, null=True)
    street = models.CharField(max_length=255, blank=True, null=True)
    building = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'pickup_points'


class ProductCategory(models.Model):
    id = models.AutoField(primary_key=True)
    category = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'product_category'


class Products(models.Model):
    id = models.AutoField(primary_key=True)
    article = models.CharField(max_length=255, blank=True, null=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    unit = models.ForeignKey('Units', on_delete=models.CASCADE, blank=True, null=True)
    price = models.IntegerField(blank=True, null=True)
    supplier = models.ForeignKey('Supplier', on_delete=models.CASCADE, blank=True, null=True)
    manufacturer = models.ForeignKey(Manufacturer, on_delete=models.CASCADE, blank=True, null=True)
    category = models.ForeignKey(ProductCategory, on_delete=models.CASCADE, blank=True, null=True)
    discount = models.IntegerField(blank=True, null=True)
    amount = models.IntegerField(blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    photo = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'products'


class ProductsInOrders(models.Model):
    id = models.AutoField(primary_key=True)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, blank=True, null=True)
    product = models.ForeignKey(Products, on_delete=models.CASCADE, blank=True, null=True)
    amount = models.IntegerField(blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'products_in_orders'


class Roles(models.Model):
    id = models.AutoField(primary_key=True)
    role = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'roles'


class Supplier(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'supplier'


class Units(models.Model):
    id = models.AutoField(primary_key=True)
    name = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'units'


class Users(models.Model):
    id = models.AutoField(primary_key=True)
    role = models.ForeignKey(Roles, on_delete=models.CASCADE)
    surname = models.CharField(max_length=255, blank=True, null=True)
    name = models.CharField(max_length=255, blank=True, null=True)
    father_name = models.CharField(max_length=255, blank=True, null=True)
    email = models.CharField(max_length=255, blank=True, null=True)
    passwd = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = True
        db_table = 'users'