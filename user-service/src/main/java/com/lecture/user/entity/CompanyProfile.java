package com.lecture.user.entity;

import jakarta.persistence.*;
import lombok.*;
import org.springframework.data.annotation.CreatedDate;
import org.springframework.data.annotation.LastModifiedDate;
import org.springframework.data.jpa.domain.support.AuditingEntityListener;

import java.math.BigDecimal;
import java.time.LocalDateTime;

@Entity
@Table(name = "company_profiles", uniqueConstraints = @UniqueConstraint(columnNames = "user_id"))
@Getter
@NoArgsConstructor
@AllArgsConstructor
@Builder
@EntityListeners(AuditingEntityListener.class)
public class CompanyProfile {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(name = "user_id", nullable = false, unique = true)
    private Long userId;

    private String industry;
    private Integer employeeCount;
    private Double averageAge;
    private String location;

    @Column(precision = 12, scale = 2)
    private BigDecimal budgetPerEmployee;

    private String interestCategory;

    @CreatedDate
    @Column(updatable = false)
    private LocalDateTime createdAt;

    @LastModifiedDate
    private LocalDateTime updatedAt;

    public void update(
            String industry,
            Integer employeeCount,
            Double averageAge,
            String location,
            BigDecimal budgetPerEmployee,
            String interestCategory) {
        this.industry = industry;
        this.employeeCount = employeeCount;
        this.averageAge = averageAge;
        this.location = location;
        this.budgetPerEmployee = budgetPerEmployee;
        this.interestCategory = interestCategory;
    }
}
