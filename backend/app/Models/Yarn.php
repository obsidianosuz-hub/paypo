<?php

namespace App\Models;

use Illuminate\Database\Eloquent\Factories\HasFactory;
use Illuminate\Database\Eloquent\Model;

class Yarn extends Model
{
    use HasFactory;

    protected $fillable = [
        'name',
        'type',
        'color_code',
        'color_name',
        'stock_kg',
        'min_stock_kg',
        'price_per_kg'
    ];

    public function scopeLowStock($query)
    {
        return $query->whereColumn('stock_kg', '<=', 'min_stock_kg');
    }
}
