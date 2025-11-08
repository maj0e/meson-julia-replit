module JuliaLib

export julia_add, julia_multiply, julia_factorial

Base.@ccallable function julia_add(x::Cdouble, y::Cdouble)::Cdouble
    return x + y
end

Base.@ccallable function julia_multiply(x::Cdouble, y::Cdouble)::Cdouble
    return x * y
end

Base.@ccallable function julia_factorial(n::Cint)::Cint
    if n <= 1
        return Cint(1)
    else
        result = 1
        for i in 2:n
            result *= i
        end
        return Cint(result)
    end
end

Base.@ccallable function julia_hello()::Cvoid
    println("Hello from Julia!")
    return nothing
end

end
